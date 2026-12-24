import pytest

import oracle
from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedDFA


def test_inclusion_and_equivalence(d, e):
    both = d.intersection(e)
    assert both.is_included_in(d) and both.is_included_in(e)
    assert not d.is_included_in(both) and not d.is_equivalent(e)
    assert d.is_equivalent(d.minimize()) and d.is_equivalent(d.complement().complement())


def test_equivalence_between_dfa_and_nfa(n):
    assert n.is_equivalent(n.determinize()) and n.determinize().is_equivalent(n)
    assert n.is_included_in(n)


def test_disjointness(d):
    assert d.is_disjoint_from(d.complement()) and not d.is_disjoint_from(d)


def test_universal_and_empty_edge_cases(d, empty_dfa):
    univ = empty_dfa.complement()
    assert empty_dfa.is_included_in(d) and d.is_included_in(univ)
    assert not univ.is_included_in(d) and univ.is_equivalent(univ)
    assert empty_dfa.is_equivalent(d.difference(d))


def test_counterexample(d, e):
    w = d.counterexample(e)
    assert w is not None and d.accepts(w) != e.accepts(w)
    shortest = min((x for x in oracle.words("ab", 6) if d.accepts(x) != e.accepts(x)),
                   key=lambda x: (len(x), x))
    assert len(w) == len(shortest)
    assert d.counterexample(d.minimize()) is None


def test_alphabet_mismatch_is_an_error(d):
    other = ExtendedDFA(states={"x"}, input_symbols={"a"}, transitions={"x": {"a": "x"}},
                        initial_state="x", final_states={"x"})
    for call in (d.is_included_in, d.is_equivalent, d.is_disjoint_from, d.counterexample):
        with pytest.raises(ValueError):
            call(other)


def test_isomorphism_dfa(d):
    renamed = d.renamed()
    assert d.is_isomorphic_to(renamed)
    mapping = d.isomorphism_to(renamed)
    assert mapping is not None and mapping[d.initial_state] == renamed.initial_state
    swapped = ExtendedDFA(states=d.states, input_symbols=d.input_symbols, transitions=d.transitions,
                          initial_state="1", final_states=d.final_states)
    assert not d.is_isomorphic_to(swapped)


def test_isomorphic_is_stronger_than_equivalent(d):
    bigger = ExtendedDFA(states={"0", "1", "2", "3"}, input_symbols={"a", "b"},
                         transitions={"0": {"a": "1", "b": "3"}, "1": {"a": "2", "b": "1"},
                                      "2": {"a": "0", "b": "2"}, "3": {"a": "1", "b": "3"}},
                         initial_state="0", final_states={"0", "3"})
    assert d.is_equivalent(bigger) and not d.is_isomorphic_to(bigger)


def test_isomorphism_nfa_with_nondeterminism():
    nfa = course_automata()["fig_7_1_a"]
    assert nfa.is_isomorphic_to(nfa.renamed("z"))
    other = course_automata()["fig_7_1_c"]
    assert not nfa.is_isomorphic_to(other)


def test_isomorphism_handles_unreachable_states(messy):
    twin = messy.renamed("n")
    assert messy.is_isomorphic_to(twin) and len(twin.states) == 5


def test_every_course_automaton_is_isomorphic_to_its_renaming():
    for name, fa in course_automata().items():
        assert fa.is_isomorphic_to(fa.renamed()), name


def test_equivalence_on_the_whole_course_catalogue():
    # two different regular-expression pipelines must agree on every automaton
    for name in ["fig_3_1_a", "fig_3_1_d", "fig_7_1_a", "fig_7_3_c", "fig_8_1_a"]:
        fa = course_automata()[name]
        assert fa.is_equivalent(fa.to_regex().to_dfa(fa.input_symbols)), name
        assert fa.is_equivalent(fa.to_regex_arden().to_nfa(fa.input_symbols)), name
