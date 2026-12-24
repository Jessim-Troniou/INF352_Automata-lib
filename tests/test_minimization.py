import pytest

import oracle
from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedDFA


def test_distinguishable_states_and_rounds(d):
    assert d.distinguishable_states() == frozenset(
        {frozenset({"0", "1"}), frozenset({"0", "2"}), frozenset({"1", "2"})})
    table = d.pair_table()
    assert table[frozenset({"0", "1"})] == 0       # final vs non-final: the empty word
    assert table[frozenset({"1", "2"})] == 1       # separated by the word 'a'


def test_pair_table_str(d):
    text = d.pair_table_str(show_round=True)
    assert text.splitlines()[1].split() == ["1", "0"]
    assert text.splitlines()[2].split() == ["2", "0", "1"]


def test_distinguishing_word(d):
    assert d.distinguishing_word("0", "1") == ""
    w = d.distinguishing_word("1", "2")
    assert w == "a"
    assert d.distinguishing_word("0", "0") is None


def test_equivalence_classes_on_redundant_dfa():
    # states 1 and 2 are equivalent copies
    r = ExtendedDFA(states={"0", "1", "2", "3"}, input_symbols={"a"},
                    transitions={"0": {"a": "1"}, "1": {"a": "3"}, "2": {"a": "3"},
                                 "3": {"a": "3"}},
                    initial_state="0", final_states={"1", "2"})
    assert frozenset({"1", "2"}) in r.equivalence_classes()
    assert not r.is_minimal()


def test_minimize_basic(d):
    m = d.minimize()
    assert len(m.states) == 3 and m.is_minimal()
    assert all(isinstance(s, frozenset) for s in m.states)
    assert sorted(d.minimize(keep_original_names=True).states) == ["0", "1", "2"]


def test_minimize_merges_and_drops_unreachable(messy):
    m = messy.minimize(keep_original_names=True)
    assert m.is_minimal()
    assert oracle.language(m, 7) == oracle.language(messy, 7)
    assert "3" not in m.states


def test_minimize_single_state_and_empty(empty_dfa):
    m = empty_dfa.minimize()
    assert len(m.states) == 1 and m.is_empty()
    univ = empty_dfa.complement().minimize()
    assert len(univ.states) == 1 and univ.is_universal()


def test_is_minimal_requires_complete(messy):
    assert not messy.is_minimal()


def test_brzozowski_matches_table_filling(d, messy):
    for dfa in (d, messy):
        b, h = dfa.brzozowski_minimize(), dfa.minimize()
        assert len(b.states) == len(h.states)
        assert b.is_equivalent(h)


def test_syntactic_monoid_counter(d):
    m = d.syntactic_monoid()
    assert len(m) == 3 and m.words() == ["", "a", "aa"]
    assert m.multiply("a", "aa") == ""
    assert m.is_commutative() and not m.is_aperiodic()
    assert m.idempotents() == [""]


def test_syntactic_monoid_uses_the_minimal_automaton():
    # a redundant DFA for "even number of a": 4 states, but the monoid is Z/2
    big = ExtendedDFA(states={"0", "1", "2", "3"}, input_symbols={"a"},
                      transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "3"},
                                   "3": {"a": "0"}},
                      initial_state="0", final_states={"0", "2"})
    assert len(big.syntactic_monoid()) == 2


def test_syntactic_monoid_aperiodic():
    only_a = ExtendedDFA(states={"0", "1"}, input_symbols={"a", "b"},
                         transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "1", "b": "1"}},
                         initial_state="0", final_states={"1"})   # contains an 'a'
    m = only_a.syntactic_monoid()
    assert m.is_aperiodic() and len(m) == 2


def test_residual_automaton(d):
    r = d.residual_automaton()
    assert sorted(r.states) == ["q0", "q1", "q2"]
    assert r.is_equivalent(d)
    assert d.residual_words() == {"q0": "", "q1": "a", "q2": "aa"}


def test_residual_of_each_state_is_a_left_quotient(d):
    r = d.residual_automaton()
    for name, word in d.residual_words().items():
        quotient = d.left_quotient_word(word)
        moved = ExtendedDFA(states=r.states, input_symbols=r.input_symbols,
                            transitions=r.transitions, initial_state=name,
                            final_states=r.final_states)
        assert moved.is_equivalent(quotient)


def test_myhill_nerode_classes(d):
    classes = d.myhill_nerode_classes()
    assert set(classes) == {"", "a", "aa"}
    assert classes["a"] == frozenset({"1"})


DFA_NAMES = [n for n, a in course_automata().items() if hasattr(a, "allow_partial")]


@pytest.mark.parametrize("name", DFA_NAMES)
def test_minimize_on_course_dfas(name):
    dfa = course_automata()[name]
    m = dfa.minimize()
    assert m.is_minimal()
    assert len(m.states) <= len(dfa.accessible_states()) + 1
    assert oracle.language(m, 7) == oracle.language(dfa, 7)
    assert m.is_isomorphic_to(dfa.brzozowski_minimize())
