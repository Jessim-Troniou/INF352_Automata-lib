import pytest

import oracle
from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedNFA


def test_epsilon_closure(n):
    assert n.epsilon_closure("p") == frozenset({"p", "r"})
    assert n.epsilon_closure("q") == frozenset({"q"})
    assert n.epsilon_closure_of_set({"p", "q"}) == frozenset({"p", "q", "r"})
    with pytest.raises(ValueError):
        n.epsilon_closure("zzz")


def test_epsilon_closure_transitive():
    chain = ExtendedNFA(states={"1", "2", "3", "4"}, input_symbols={"a"},
                        transitions={"1": {"": {"2"}}, "2": {"": {"3"}},
                                     "3": {"a": {"4"}}, "4": {}},
                        initial_state="1", final_states={"4"})
    assert chain.epsilon_closure("1") == frozenset({"1", "2", "3"})


def test_remove_epsilon_transitions(n):
    free = n.remove_epsilon_transitions()
    assert all(label != "" for _p, label, _q in free._symbolic_edges())
    assert oracle.language(free, 7) == oracle.language(n, 7)
    assert n.eliminate_lambda().is_equivalent(n)


def test_remove_epsilon_returns_same_when_nothing_to_do():
    plain = course_automata()["fig_3_1_c"]
    assert plain.remove_epsilon_transitions() is plain


def test_determinize(n):
    dfa = n.determinize()
    assert dfa.is_complete() and dfa.is_deterministic()
    assert oracle.language(dfa, 7) == oracle.language(n, 7)
    assert n.to_dfa().is_equivalent(dfa)


def test_determinize_builds_only_reachable_subsets():
    blow = ExtendedNFA(states={"0", "1", "2", "3"}, input_symbols={"a", "b"},
                       transitions={"0": {"a": {"0"}, "b": {"0", "1"}},
                                    "1": {"a": {"2"}, "b": {"2"}},
                                    "2": {"a": {"3"}, "b": {"3"}}, "3": {}},
                       initial_state="0", final_states={"3"})   # 3rd symbol from the end is b
    assert len(blow.determinize().states) == 8


def test_is_deterministic(d, n):
    assert d.is_deterministic() and not n.is_deterministic()
    assert not course_automata()["fig_7_1_a"].is_deterministic()
    assert course_automata()["fig_3_1_c"].is_deterministic()


def test_reverse_nfa_and_dfa(n, d):
    for fa in (n, d):
        r = fa.reverse()
        for w in oracle.words("ab", 6):
            assert r.accepts(w[::-1]) == fa.accepts(w)


def test_reverse_without_final_state_is_empty(empty_dfa):
    assert empty_dfa.reverse().is_empty()


def test_union_concatenation_star(d, e):
    u, c, s = d.union(e.to_dfa()), d.concatenation(e), d.kleene_star()
    nu = type(c).union(d, e)       # the ε-NFA version (class-level call)
    for w in oracle.words("ab", 6):
        assert u.accepts(w) == (d.accepts(w) or e.accepts(w))
        assert nu.accepts(w) == (d.accepts(w) or e.accepts(w))
        assert c.accepts(w) == any(d.accepts(w[:i]) and e.accepts(w[i:]) for i in range(len(w) + 1))
    assert s.accepts("") and s.accepts("aaaaaa") and not s.accepts("aa")
    assert s.accepts("aaabaaa")


def test_kleene_star_of_empty_language(empty_dfa):
    s = empty_dfa.kleene_star()
    assert s.accepts("") and not s.accepts("a")


def test_union_of_nfa_keeps_states_apart(n):
    u = n.union(n)
    assert len(u.states) == 2 * len(n.states) + 1
    assert oracle.language(u, 6) == oracle.language(n, 6)


def test_shuffle(d, e):
    from automata_extensions.fa import ExtendedDFA
    ab = ExtendedDFA(states={"0", "1", "2", "x"}, input_symbols={"a", "b"},
                     transitions={"0": {"a": "1", "b": "x"}, "1": {"b": "2", "a": "x"},
                                  "2": {"a": "x", "b": "x"}, "x": {"a": "x", "b": "x"}},
                     initial_state="0", final_states={"2"})              # exactly "ab"
    only_b = ExtendedDFA(states={"0", "1", "x"}, input_symbols={"a", "b"},
                         transitions={"0": {"b": "1", "a": "x"}, "1": {"a": "x", "b": "x"},
                                      "x": {"a": "x", "b": "x"}},
                         initial_state="0", final_states={"1"})         # exactly "b"
    s = ab.shuffle(only_b)
    assert {w for w in oracle.words("ab", 4) if s.accepts(w)} == {"abb", "bab", "abb"}


def test_thompson_from_regex():
    nfa = ExtendedNFA.from_regex("(a|b)*a", input_symbols={"a", "b"})
    assert nfa.accepts("aba") and not nfa.accepts("ab")
    assert isinstance(nfa, ExtendedNFA)
    with pytest.raises(ValueError):
        ExtendedNFA.from_regex("abc", input_symbols={"a", "b"})


def test_thompson_state_count_is_linear():
    nfa = ExtendedNFA.from_regex("(ab|c)*d")
    assert len(nfa.states) <= 2 * 12


NFA_NAMES = [k for k, a in course_automata().items() if not hasattr(a, "allow_partial")]


@pytest.mark.parametrize("name", NFA_NAMES)
def test_course_nfas_all_conversions(name):
    nfa = course_automata()[name]
    ref = oracle.language(nfa, 6)
    assert oracle.language(nfa.determinize(), 6) == ref
    assert oracle.language(nfa.remove_epsilon_transitions(), 6) == ref
    assert oracle.language(nfa.minimize(), 6) == ref
    assert nfa.reverse().is_equivalent(nfa.reverse().to_dfa())
    assert {w for w in oracle.words(nfa.input_symbols, 5) if nfa.reverse().accepts(w[::-1])} == \
           {w for w in oracle.words(nfa.input_symbols, 5) if nfa.accepts(w)}


def test_epsilon_cycle_does_not_make_the_language_infinite():
    loop = ExtendedNFA(states={"p", "q", "r"}, input_symbols={"a"},
                       transitions={"p": {"": {"q"}, "a": {"r"}}, "q": {"": {"p"}}, "r": {}},
                       initial_state="p", final_states={"r"})
    assert loop.has_cycle()                       # the graph does contain a cycle ...
    assert loop.is_finite()                       # ... but it produces no new word: L = {a}
    assert {w for w in ("", "a", "aa") if loop.accepts(w)} == {"a"}


def test_letter_cycle_next_to_an_epsilon_cycle_is_infinite():
    both = ExtendedNFA(states={"p", "q", "r"}, input_symbols={"a"},
                       transitions={"p": {"": {"q"}, "a": {"r"}}, "q": {"": {"p"}},
                                    "r": {"a": {"r"}}},
                       initial_state="p", final_states={"r"})
    assert not both.is_finite()


def test_restrict_nfa_with_implicit_empty_row():
    nfa = ExtendedNFA(states={"s", "f"}, input_symbols={"a"},
                      transitions={"s": {"a": {"f"}}},
                      initial_state="s", final_states={"f"})
    for result in (nfa.trim(), nfa.induced_subautomaton({"s", "f"})):
        assert result.accepts("a")
        assert not result.accepts("aa")
        assert not result.transitions["f"]
    assert "f" not in nfa.transitions
