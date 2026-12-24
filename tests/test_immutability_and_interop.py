import pytest

import oracle
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata_extensions.fa import ExtendedDFA, ExtendedFA, ExtendedNFA


def snapshot(fa):
    return (repr(sorted(map(str, fa.states))), repr(fa.transitions), repr(fa.initial_state),
            repr(sorted(map(str, fa.final_states))), repr(sorted(fa.input_symbols)))


def test_the_extensions_inherit_from_the_library(d, n):
    assert isinstance(d, DFA) and isinstance(n, NFA) and isinstance(d, ExtendedFA)
    assert issubclass(ExtendedDFA, DFA) and issubclass(ExtendedNFA, NFA)


def test_no_method_mutates_its_receiver(d, n, messy, e):
    calls = [
        lambda x: x.trim(), lambda x: x.reverse(), lambda x: x.to_dfa(), lambda x: x.minimize(),
        lambda x: x.complement(), lambda x: x.kleene_star(), lambda x: x.to_regex(),
        lambda x: x.to_regex_arden(), lambda x: x.renamed(),
        lambda x: x.left_quotient_word("a"), lambda x: x.right_quotient_word("a"),
        lambda x: x.remove_epsilon_transitions(), lambda x: x.brzozowski_minimize(),
        lambda x: x.concatenation(x), lambda x: x.union(x),
        lambda x: x.induced_subautomaton({x.initial_state}), lambda x: x.dot(),
        lambda x: x.tikz(), lambda x: x.syntactic_monoid(), lambda x: x.residual_automaton(),
        lambda x: x.prefix_closed_sublanguage(), lambda x: x.to_grammar(),
        lambda x: x.run("ab"), lambda x: x.equation_system().solve()]
    for fa in (d, n, messy, e):
        before = snapshot(fa)
        for call in calls:
            call(fa)
        assert snapshot(fa) == before


def test_attributes_are_frozen(d):
    with pytest.raises(Exception):
        d.states = frozenset()
    with pytest.raises(Exception):
        d.transitions["0"]["a"] = "2"


def test_results_are_new_objects(d):
    assert d.minimize() is not d and d.reverse() is not d and d.trim() is not d
    assert d.complement() is not d


def test_results_are_extended_objects(d, n):
    for result in (d.reverse(), d.kleene_star(), n.determinize(), n.remove_epsilon_transitions(),
                   d.project({"a": "a"}), d.quotient_by({q: q for q in d.states})):
        assert isinstance(result, ExtendedFA)


def test_plain_library_automata_are_accepted_as_arguments(d):
    plain = DFA(states={"x", "y"}, input_symbols={"a", "b"},
                transitions={"x": {"a": "y", "b": "x"}, "y": {"a": "x", "b": "y"}},
                initial_state="x", final_states={"x"})
    assert d.intersection(plain).accepts("") and not d.is_equivalent(plain)
    both = d.intersection(plain)
    assert all(both.accepts(w) == (d.accepts(w) and plain.accepts_input(w))
               for w in oracle.words("ab", 6))
    plain_nfa = NFA(states={"x"}, input_symbols={"a", "b"}, transitions={"x": {"a": {"x"}}},
                    initial_state="x", final_states={"x"})
    assert d.concatenation(plain_nfa).accepts("aaa")


def test_library_methods_still_work_on_extended_automata(d):
    assert d.accepts_input("aaa") and not d.accepts_input("aa")
    copy = d.copy()
    assert isinstance(copy, ExtendedDFA) and copy.is_equivalent(d)
    d.validate()
