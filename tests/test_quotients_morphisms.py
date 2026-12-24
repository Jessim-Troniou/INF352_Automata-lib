import pytest

import oracle
from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.mark.parametrize("word", ["", "a", "ab", "aa", "bab", "aaa"])
def test_left_quotient_dfa_nfa(d, n, word):
    for fa in (d, n):
        q = fa.left_quotient_word(word)
        for u in oracle.words("ab", 5):
            assert q.accepts(u) == fa.accepts(word + u)


@pytest.mark.parametrize("word", ["", "a", "ab", "aa", "bab", "aaa"])
def test_right_quotient_direct_and_by_duality(d, n, word):
    for fa in (d, n):
        q = fa.right_quotient_word(word)
        for u in oracle.words("ab", 5):
            assert q.accepts(u) == fa.accepts(u + word)
    dual = ExtendedNFA.right_quotient_word(d, word)        # generic (reverse-based) version
    assert dual.is_equivalent(d.right_quotient_word(word))


def test_quotient_by_word_outside_alphabet(d):
    assert d.left_quotient_word("c").is_empty() and d.right_quotient_word("c").is_empty()
    assert ExtendedNFA.left_quotient_word(d, "c").is_empty()


def test_left_quotient_on_partial_dfa(messy):
    assert messy.left_quotient_word("b").is_empty()          # "b" leads to the dead state
    assert messy.left_quotient_word("a").accepts("b")
    assert messy.left_quotient_word("zz").is_empty()


def test_left_quotient_of_the_residual_matches_nerode(d):
    assert d.left_quotient_word("aaa").is_equivalent(d)
    assert d.left_quotient_word("a").is_equivalent(d.left_quotient_word("aaaa"))


def test_is_morphism_to(d):
    ident = {"0": "0", "1": "1", "2": "2"}
    assert d.is_morphism_to(d, ident)
    assert not d.is_morphism_to(d, {"0": "1", "1": "1", "2": "2"})        # initial not preserved
    assert not d.is_morphism_to(d, {"0": "0", "1": "0", "2": "2"})        # edge not preserved
    assert not d.is_morphism_to(d, {"0": "0"})                              # not total


def test_morphism_final_states_strictness(d):
    loose = ExtendedDFA(states={"p", "q"}, input_symbols={"a", "b"},
                        transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "q", "b": "q"}},
                        initial_state="p", final_states={"p"})
    assert d.is_morphism_to(loose, {"0": "p", "1": "q", "2": "q"}) is False   # a-edge 2->0 broken
    assert d.is_morphism_to(d, {"0": "0", "1": "1", "2": "2"}, strict=True)


def test_quotient_by_merges_states(d):
    merged = d.quotient_by({"0": "0", "1": "0", "2": "2"})
    assert merged.states == frozenset({"0", "2"}) and isinstance(merged, ExtendedNFA)
    assert not merged.is_deterministic()
    with pytest.raises(ValueError):
        d.quotient_by({"0": "0"})


def test_quotient_by_identity_is_equivalent(d):
    assert d.quotient_by({q: q for q in d.states}).is_equivalent(d)


def test_project(d):
    p = d.project({"a": "x", "b": None})
    assert p.accepts("xxx") and not p.accepts("xx") and p.accepts("")
    assert p.input_symbols == frozenset({"x"})
    same = d.project({})
    assert same.is_equivalent(d)


def test_relabel_and_renamed(d):
    r = d.renamed()
    assert sorted(r.states) == ["q0", "q1", "q2"] and r.initial_state == "q0"
    assert isinstance(r, ExtendedDFA) and r.is_equivalent(d)
    with pytest.raises(ValueError):
        d.relabel({"0": "x", "1": "x", "2": "y"})
