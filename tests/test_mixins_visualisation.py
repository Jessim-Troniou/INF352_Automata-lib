import json
import re
import shutil
import xml.etree.ElementTree as ET

import pytest

from automata_extensions.fa import ExtendedNFA


def test_dot_structure(d):
    text = d.dot()
    assert text.startswith("digraph") and text.rstrip().endswith("}")
    assert text.count("doublecircle") == 1 and text.count("shape=circle") == 2
    assert 'label="a"' in text and "__start__ -> s0" in text


def test_dot_merges_parallel_edges_and_shows_epsilon(n):
    t = ExtendedNFA(states={"1", "2"}, input_symbols={"a", "b"},
                    transitions={"1": {"a": {"2"}, "b": {"2"}, "": {"2"}}, "2": {}},
                    initial_state="1", final_states={"2"}).dot()
    assert 'label="a,b,ε"' in t or 'label="a,b,ε"' in t.replace("ε,", "ε,")
    assert t.count("->") == 2                      # start arrow + one merged edge


def test_dot_escapes_quotes():
    from automata_extensions.fa import ExtendedDFA
    odd = ExtendedDFA(states={'a"b'}, input_symbols={"x"}, transitions={'a"b': {"x": 'a"b'}},
                      initial_state='a"b', final_states={'a"b'})
    assert 'a\\"b' in odd.dot()


def test_tikz_and_latex(d):
    t = d.tikz()
    assert t.startswith("\\begin{tikzpicture}") and t.rstrip().endswith("\\end{tikzpicture}")
    assert t.count("\\node") == 3 and "initial" in t and "accepting" in t and "loop above" in t
    assert "(s2) edge [bend left=" in t              # the backward edge goes round s1
    assert "(s0) edge  node {a} (s1)" in t           # a forward neighbour edge stays straight
    doc = d.latex()
    assert "\\documentclass" in doc and "\\usetikzlibrary{automata" in doc
    assert "\\end{document}" in doc


def test_tikz_bends_opposite_edges(e):
    assert "bend left" in e.tikz()


def test_tikz_escapes_special_characters():
    from automata_extensions.fa import ExtendedDFA
    odd = ExtendedDFA(states={"a_b"}, input_symbols={"x"}, transitions={"a_b": {"x": "a_b"}},
                      initial_state="a_b", final_states=set())
    assert "a\\_b" in odd.tikz()


def test_builtin_svg_is_valid_xml(d, n):
    for fa in (d, n):
        svg = fa.svg(engine="builtin")
        root = ET.fromstring(svg)
        assert root.tag.endswith("svg")
        assert svg.count('class="state"') == len(fa.states)


def test_svg_written_to_file(d, tmp_path):
    target = tmp_path / "d.svg"
    d.svg(path=str(target), engine="builtin")
    assert target.read_text(encoding="utf-8").startswith("<svg")
    with pytest.raises(ValueError):
        d.svg(engine="nope")


def test_graphviz_outputs(d, tmp_path):
    if shutil.which("dot") is None:
        pytest.skip("Graphviz not installed")
    assert "<svg" in d.svg(engine="graphviz")
    assert d.png()[:4] == b"\x89PNG"
    assert d.pdf()[:4] == b"%PDF"
    out = tmp_path / "x.png"
    assert d.png(str(out)) == str(out) and out.stat().st_size > 100


def test_graphviz_missing_gives_a_clear_error(d):
    import os
    old = os.environ.get("GRAPHVIZ_DOT")
    os.environ["GRAPHVIZ_DOT"] = "/definitely/not/dot"
    try:
        with pytest.raises(Exception):
            d.png()
    finally:
        if old is None:
            del os.environ["GRAPHVIZ_DOT"]
        else:
            os.environ["GRAPHVIZ_DOT"] = old


def test_animation_page(d, n):
    page = d.animate("aab")
    assert page.startswith("<!DOCTYPE html>") and "<svg" in page and "const data" in page
    payload = json.loads(re.search(r"const data = (\{.*?\});\n", page, re.S).group(1))
    assert payload["word"] == ["a", "a", "b"] and payload["accepted"] is False
    assert len(payload["steps"]) == 4
    nfa_page = n.animate("ab")
    nfa_payload = json.loads(re.search(r"const data = (\{.*?\});\n", nfa_page, re.S).group(1))
    assert nfa_payload["accepted"] is True and len(nfa_payload["steps"][0]) == 2


def test_animation_written_to_file(d, tmp_path):
    out = tmp_path / "anim.html"
    d.animate("aaa", path=str(out))
    assert "Word accepted" in out.read_text(encoding="utf-8")


@pytest.mark.parametrize("which", ["fig_3_1_d", "fig_8_1_b", "fig_7_3_c", "determinized"])
def test_generated_latex_really_compiles(which, tmp_path):
    """The only reliable check of tikz(): run pdflatex (skipped when it is not installed)."""
    import subprocess
    from automata_extensions.examples import course_automata
    if shutil.which("pdflatex") is None:
        pytest.skip("pdflatex not installed")
    automata = course_automata()
    fa = (automata["fig_8_1_a"].determinize() if which == "determinized" else automata[which])
    source = tmp_path / "auto.tex"
    source.write_text(fa.latex(), encoding="utf-8")
    done = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", source.name],
                          cwd=str(tmp_path), capture_output=True, text=True)
    assert done.returncode == 0, done.stdout[-800:]
    assert (tmp_path / "auto.pdf").exists()


def test_tikz_uses_the_arrows_meta_tip(d):
    assert "stealth'" not in d.tikz() and "Stealth" in d.tikz()


def test_terminal_loop_clears_the_vertical_edge():
    """The loop label on C stays to the right of the incoming B to C edge."""
    from automata_extensions import ExtendedDFA

    mini = ExtendedDFA(states=set("ABC"), input_symbols=set("01"), initial_state="A",
                       final_states={"A"}, transitions={
                           "A": {"0": "C", "1": "B"}, "B": {"0": "A", "1": "C"},
                           "C": {"0": "C", "1": "C"}})
    svg = ET.fromstring(mini.svg(engine="builtin"))
    labels = {node.text: float(node.attrib["x"]) for node in svg.findall(".//{*}text")}
    assert labels["C"] == labels["B"]
    assert labels["C"] + 40 < labels["0,1"] < float(svg.attrib["width"]) - 15
