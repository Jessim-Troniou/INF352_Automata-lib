"""Regenerate the pictures used by the README (needs Graphviz for PNG).  Run from the project root:

    python examples/generate_diagrams.py
"""
import os

from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedDFA
from automata_extensions.grammar import Grammar
from automata_extensions.regex import parse_regex

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "img")
os.makedirs(OUT, exist_ok=True)


def save(automaton, name):
    automaton.svg(os.path.join(OUT, name + ".svg"))
    try:
        automaton.png(os.path.join(OUT, name + ".png"))
    except RuntimeError as exc:                 # Graphviz missing: the SVG is enough
        print("PNG skipped for", name, "-", exc)


d = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "2", "b": "1"},
                 "2": {"a": "0", "b": "2"}},
    initial_state="0", final_states={"0"})
save(d, "compteur_mod3")

table = course_automata()["table_6_1_a"]
save(table, "minimisation_avant")
save(table.minimize().renamed(), "minimisation_apres")

eps = course_automata()["fig_8_1_a"]
save(eps, "epsilon_nfa")
save(eps.determinize().renamed(), "epsilon_nfa_determinise")

regex = parse_regex("(a|b)*abb")
save(regex.to_nfa(), "thompson")
save(regex.to_dfa(), "derivees_brzozowski")

messy = ExtendedDFA(
    states={"0", "1", "2", "3", "4"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "4"}, "1": {"b": "2"}, "2": {"a": "2"},
                 "3": {"a": "2"}, "4": {"a": "4", "b": "4"}},
    initial_state="0", final_states={"2"}, allow_partial=True)
save(messy, "emonde_avant")
save(messy.trim(), "emonde_apres")

tree = Grammar.from_string("S -> aSb | ε").parse("aabb")
with open(os.path.join(OUT, "arbre_anbn.svg"), "w", encoding="utf-8") as handle:
    handle.write(tree.to_svg())
with open(os.path.join(OUT, "..", "exemple_tikz.tex"), "w", encoding="utf-8") as handle:
    handle.write(d.latex())
d.animate("aaab", path=os.path.join(OUT, "..", "exemple_animation.html"))
print("done:", sorted(os.listdir(OUT)))
