import pytest

import oracle
from automata_extensions.fa import ExtendedDFA


def test_accessible_states(messy, d):
    assert messy.accessible_states() == frozenset({"0", "1", "2", "4"})
    assert d.accessible_states() == frozenset({"0", "1", "2"})
    assert isinstance(messy.accessible_states(), frozenset)


def test_is_accessible(messy):
    assert messy.is_accessible("2")
    assert not messy.is_accessible("3")
    with pytest.raises(ValueError):
        messy.is_accessible("nope")


def test_coaccessible_states(messy):
    assert messy.coaccessible_states() == frozenset({"0", "1", "2", "3"})
    assert messy.is_coaccessible("3") and not messy.is_coaccessible("4")


def test_useful_and_trim(messy):
    assert messy.useful_states() == frozenset({"0", "1", "2"})
    assert not messy.is_trim()
    t = messy.trim()
    assert t.states == frozenset({"0", "1", "2"})
    assert t.is_trim()
    assert oracle.language(t, 6) == oracle.language(messy, 6)


def test_trim_empty_language_keeps_initial(empty_dfa):
    t = empty_dfa.trim()
    assert t.states == frozenset({"s"}) and t.is_empty()


def test_trim_single_state():
    one = ExtendedDFA(states={"x"}, input_symbols={"a"}, transitions={"x": {"a": "x"}},
                      initial_state="x", final_states={"x"})
    assert one.is_trim() and one.trim().states == frozenset({"x"})


def test_reachable_states(messy):
    assert messy.reachable_states("1") == frozenset({"1", "2"})
    assert messy.reachable_states("3") == frozenset({"3", "2"})


def test_predecessors_successors_graph(d):
    assert d.predecessors_graph("1") == frozenset({"0", "1"})
    assert d.successors_graph("1") == frozenset({"1", "2"})


def test_bfs_dfs_orders(d):
    assert d.bfs() == ["0", "1", "2"]
    assert d.dfs() == ["0", "1", "2"]
    assert d.dfs(recursive=True) == d.dfs()


def test_bfs_dfs_tree_shape():
    t = ExtendedDFA(states=set("123456"), input_symbols={"a", "b"},
                    transitions={"1": {"a": "2", "b": "3"}, "2": {"a": "4", "b": "5"},
                                 "3": {"a": "6"}, "4": {}, "5": {}, "6": {}},
                    initial_state="1", final_states={"6"}, allow_partial=True)
    assert t.bfs() == ["1", "2", "3", "4", "5", "6"]
    assert t.dfs() == ["1", "2", "4", "5", "3", "6"]
    assert t.dfs(recursive=True) == t.dfs()


def test_strongly_connected_components(messy, d):
    comps = messy.strongly_connected_components()
    assert frozenset({"2"}) in comps and frozenset({"4"}) in comps
    assert {q for c in comps for q in c} == set(messy.states)
    assert d.strongly_connected_components() == [frozenset({"0", "1", "2"})]
    assert d.is_strongly_connected() and not messy.is_strongly_connected()


def test_has_cycle(messy):
    assert messy.has_cycle()                       # loop on 2 (and on 4)
    assert messy.has_cycle_from("0")
    assert messy.has_cycle_from("2")
    line = ExtendedDFA(states={"a", "b"}, input_symbols={"x"},
                       transitions={"a": {"x": "b"}, "b": {}},
                       initial_state="a", final_states={"b"}, allow_partial=True)
    assert not line.has_cycle() and not line.has_cycle_from("a")


def test_has_cycle_from_ignores_unreachable_cycle():
    g = ExtendedDFA(states={"s", "t", "u"}, input_symbols={"x"},
                    transitions={"s": {"x": "t"}, "t": {}, "u": {"x": "u"}},
                    initial_state="s", final_states={"t"}, allow_partial=True)
    assert g.has_cycle() and not g.has_cycle_from("s") and g.has_cycle_from("u")


def test_is_empty_and_is_finite(d, messy, empty_dfa):
    assert not d.is_empty() and not d.is_finite()
    assert empty_dfa.is_empty() and empty_dfa.is_finite()
    assert not messy.is_empty() and not messy.is_finite()   # 'ab a*' is infinite
    finite = ExtendedDFA(states={"0", "1", "2", "z"}, input_symbols={"a", "b"},
                         transitions={"0": {"a": "1", "b": "z"}, "1": {"a": "z", "b": "2"},
                                      "2": {"a": "z", "b": "z"}, "z": {"a": "z", "b": "z"}},
                         initial_state="0", final_states={"1", "2"})
    assert finite.is_finite() and finite.has_cycle()        # the cycle is in the dead state


def test_induced_subautomaton(d):
    sub = d.induced_subautomaton({"0", "1"})
    assert sub.states == frozenset({"0", "1"})
    assert sub.transitions["1"] == {"b": "1"}
    with pytest.raises(ValueError):
        d.induced_subautomaton({"1", "2"})          # initial state missing
    with pytest.raises(ValueError):
        d.induced_subautomaton({"0", "zzz"})


def test_is_complete_and_complete(messy):
    assert not messy.is_complete()
    c = messy.complete()
    assert c.is_complete() and "sink" in c.states
    assert oracle.language(c, 6) == oracle.language(messy, 6)
    assert c.complete() is c
    with pytest.raises(ValueError):
        messy.complete(trap_state="0")


def test_complete_custom_trap(messy):
    assert "T" in messy.complete(trap_state="T").states


def test_complement_is_exact(d, messy):
    for dfa in (d, messy):
        c = dfa.complement()
        for w in oracle.words("ab", 6):
            assert c.accepts(w) != dfa.accepts(w)


def test_complement_forgetting_completion_would_be_wrong(messy):
    # "aa" blocks at state 1, whereas "bb" follows defined edges to state 4.
    assert messy.states_trace("aa")[-1] == frozenset()
    assert messy.states_trace("bb")[-1] == {"4"}
    complement = messy.complement()
    for word in ("aa", "bb"):
        assert not messy.accepts(word)
        assert complement.accepts(word)


def test_complement_minify(d):
    c = d.complement(minify=True, retain_names=True)
    assert c.is_minimal() and len(c.states) == 3
    assert c.accepts("a") and not c.accepts("aaa")


def test_is_universal(d, empty_dfa):
    assert not d.is_universal()
    assert empty_dfa.complement().is_universal()


def test_product_and_set_operations(d, e):
    inter, union, diff = d.intersection(e), d.union(e), d.difference(e)
    for w in oracle.words("ab", 7):
        a, b = d.accepts(w), e.accepts(w)
        assert inter.accepts(w) == (a and b)
        assert union.accepts(w) == (a or b)
        assert diff.accepts(w) == (a and not b)
    xor = d.product(e, lambda x, y: x != y)
    assert all(xor.accepts(w) == (d.accepts(w) != e.accepts(w)) for w in oracle.words("ab", 6))


def test_product_is_lazy(d, e):
    assert len(d.product(e).states) <= len(d.states) * len(e.states)
    only_reachable = d.product(d)
    assert len(only_reachable.states) == 3               # diagonal only, not 9


def test_product_alphabet_mismatch(d):
    other = ExtendedDFA(states={"x"}, input_symbols={"a", "c"},
                        transitions={"x": {"a": "x", "c": "x"}}, initial_state="x",
                        final_states={"x"})
    for op in (d.intersection, d.union, d.difference, d.product):
        with pytest.raises(ValueError):
            op(other)


def test_chaining_returns_extended_objects(messy):
    result = messy.trim().complete().minimize()
    assert isinstance(result, ExtendedDFA)
    assert oracle.language(result, 6) == oracle.language(messy, 6)


def test_prefix_closed(d, messy):
    assert not d.is_prefix_closed()
    pc = d.prefix_closed_sublanguage()
    assert pc.is_prefix_closed() and pc.accepts("") and pc.accepts("bbb") and not pc.accepts("aaa")
    for w in oracle.words("ab", 6):
        expected = all(d.accepts(w[:i]) for i in range(len(w) + 1))
        assert pc.accepts(w) == expected
    assert pc.is_prefix_closed()
    only_b = ExtendedDFA(states={"0"}, input_symbols={"a", "b"}, transitions={"0": {"b": "0"}},
                         initial_state="0", final_states={"0"}, allow_partial=True)
    assert only_b.is_prefix_closed()


def test_prefix_closed_sublanguage_initial_not_final(messy):
    assert messy.prefix_closed_sublanguage().is_empty()
