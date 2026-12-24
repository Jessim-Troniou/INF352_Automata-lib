import pytest

from automata_extensions.fa import ExtendedGNFA
from automata_extensions.fa.generalized import GeneralizedAutomaton
from automata_extensions.regex import EMPTY
from automata_extensions.utils import (ensure_extended, fresh_state, sorted_states, state_key,
                                       state_label, target_set)


def build_gnfa():
    """i -a-> q, q -b-> q, q -ε-> f, with the 'None = no edge' convention of automata-lib."""
    return ExtendedGNFA(
        states={"i", "q", "f"}, input_symbols={"a", "b"},
        transitions={"i": {"i": None, "q": "a", "f": None},
                     "q": {"i": None, "q": "b", "f": ""},
                     "f": {}},
        initial_state="i", final_state="f")


def test_gnfa_graph_algorithms():
    g = build_gnfa()
    assert g.accessible_states() == frozenset({"i", "q", "f"})
    assert g.coaccessible_states() == frozenset({"i", "q", "f"})
    assert g.is_trim() and g.has_cycle() and not g.is_empty()
    assert g.bfs() == ["i", "q", "f"]
    assert [sorted(c) for c in g.strongly_connected_components()] == [["f"], ["i"], ["q"]]


def test_gnfa_induced_and_trim():
    g = build_gnfa()
    assert g.trim().states == g.states
    with pytest.raises(ValueError):
        g.induced_subautomaton({"i", "q"})


def test_gnfa_drawings_and_limits():
    g = build_gnfa()
    assert "digraph" in g.dot() and "\\node" in g.tikz() and "<svg" in g.svg(engine="builtin")
    with pytest.raises(NotImplementedError):
        g.accepts("a")
    with pytest.raises(NotImplementedError):
        g.is_deterministic()


def test_gnfa_keeps_the_library_to_regex():
    assert isinstance(build_gnfa().to_regex(), str)


def test_generalized_automaton_elimination(d):
    g = GeneralizedAutomaton.from_fa(d)
    assert g.initial != g.final and set(g.internal_states()) == {"0", "1", "2"}
    with pytest.raises(ValueError):
        g.eliminate(g.initial)
    done = g.eliminate_all()
    assert done.internal_states() == [] and done.regex() != EMPTY
    assert "start" in str(g)


def test_state_key_total_order():
    mixed = [3, "b", ("x", 1), frozenset({"b", "a"}), "a", 1.5, frozenset({"a"})]
    first = sorted_states(mixed)
    assert sorted_states(reversed(mixed)) == first            # order independent of the input order
    assert state_label(frozenset({"b", "a"})) == "{a,b}" and state_label(("p", "q")) == "(p,q)"
    assert state_key("a") < state_key("b")


def test_fresh_state_and_target_set():
    assert fresh_state({"sink", "sink_1"}) == "sink_2" and fresh_state(set(), "x") == "x"
    assert target_set("2") == frozenset({"2"}) and target_set({"a", "b"}) == frozenset({"a", "b"})


def test_ensure_extended_rejects_unknown_objects():
    with pytest.raises(TypeError):
        ensure_extended(object())


def test_trim_empty_gnfa_keeps_endpoints_without_adding_a_path():
    g = ExtendedGNFA(
        states={"i", "q", "f"}, input_symbols={"a"},
        transitions={"i": {"q": "a", "f": None},
                     "q": {"q": "a", "f": None}, "f": {}},
        initial_state="i", final_state="f",
    )
    trimmed = g.trim()
    assert trimmed.states == {"i", "f"}
    assert trimmed.initial_state == "i" and trimmed.final_state == "f"
    assert trimmed.transitions["i"]["f"] is None
    assert trimmed.is_empty() and trimmed.trim().is_empty()
    assert trimmed.to_regex() is None
    assert g.states == {"i", "q", "f"}
