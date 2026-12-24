"""Contracts at the boundary between the TD algorithms and automata-lib 9.2.0."""
import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions import ExtendedDFA, ExtendedNFA, parse_regex
from automata_extensions.examples import course_automata


@pytest.mark.parametrize("operation", ["union", "intersection", "difference"])
@pytest.mark.parametrize("minify", [False, True])
def test_mixed_product_is_total_and_keeps_extended_type(messy, n, operation, minify):
    left = DFA(**messy.input_parameters).to_complete(trap_state="sink")
    right = DFA.from_nfa(NFA(**n.input_parameters), minify=False).to_complete()
    expected = getattr(left, operation)(right, minify=minify)
    actual = getattr(messy, operation)(NFA(**n.input_parameters), minify=minify)
    assert isinstance(actual, ExtendedDFA)
    assert actual.is_complete()
    assert DFA(**actual.input_parameters) == expected
    if minify:
        assert actual.is_minimal()
    else:
        assert all(isinstance(state, tuple) and len(state) == 2 for state in actual.states)


def test_native_minification_preserves_reachable_sink_on_total_partial_flag():
    d = ExtendedDFA(states={"s", "p"}, input_symbols={"a"},
                    transitions={"s": {"a": "p"}, "p": {"a": "p"}},
                    initial_state="s", final_states={"s"}, allow_partial=True)
    m = d.minimize()
    assert m.is_complete() and m.is_equivalent(d)
    assert m.states == {frozenset({"s"}), frozenset({"p"})}
    assert d.minimize(keep_original_names=True).states == {"s", "p"}


def test_td_epsilon_automaton_keeps_the_empty_subset():
    n = course_automata()["fig_8_1_a"]
    d = n.determinize()
    assert d.initial_state == frozenset({"0", "3"})
    assert d.transitions[d.initial_state]["b"] == frozenset()
    assert len(d.states) == 6 and d.is_complete()


def test_epsilon_elimination_distinguishes_teaching_and_native_versions():
    n = ExtendedNFA(states={"s", "f"}, input_symbols={"a"}, initial_state="s",
                    transitions={"s": {"": {"f"}}}, final_states={"f"})
    assert n.eliminate_lambda().states == {"s"}
    assert n.remove_epsilon_transitions().states == n.states
    assert n.eliminate_lambda().is_equivalent(n.remove_epsilon_transitions())
    assert n.to_regex().accepts("") and not n.to_regex().accepts("a")


def test_labels_outside_the_shared_regex_syntax_are_literals():
    n = ExtendedNFA.from_regex(r"\*\.")
    assert n.accepts("*.") and not n.accepts("ab")
    assert n.to_dfa().to_regex().accepts("*.")
    assert ExtendedNFA.from_regex("∅").is_empty()


def test_native_text_and_explicit_thompson_tree_describe_the_same_language():
    n = ExtendedNFA.from_regex("(10)*")
    tree = parse_regex("(10)*").to_nfa()
    assert isinstance(n, ExtendedNFA) and len(tree.states) == 6
    assert n.is_equivalent(tree)
    minimum = n.determinize().minimize()
    assert minimum.to_regex().to_nfa().is_equivalent(tree)


def test_mirror_and_shuffle_accept_native_operands_with_epsilon(n, d):
    native = NFA(**n.input_parameters)
    mirror = d.reverse()
    assert isinstance(mirror, ExtendedNFA)
    expected = NFA.from_dfa(DFA(**d.input_parameters)).shuffle_product(native)
    result = d.shuffle(native)
    assert isinstance(result, ExtendedNFA)
    assert DFA.from_nfa(NFA(**result.input_parameters)) == DFA.from_nfa(expected)
    assert mirror.reverse().is_equivalent(d)
