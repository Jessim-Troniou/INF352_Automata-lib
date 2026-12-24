import pytest


def test_accepts(d, n):
    assert d.accepts("aaa") and d.accepts("") and not d.accepts("a")
    assert n.accepts("") and n.accepts("aaa") and n.accepts("abb") and not n.accepts("b")
    assert not d.accepts("aac")                  # letter outside the alphabet: rejected


def test_accepts_accepts_lists_of_symbols(d):
    assert d.accepts(["a", "a", "a"]) and not d.accepts(["a"])


def test_states_trace_dfa_and_nfa(d, n):
    assert d.states_trace("aa") == [frozenset({"0"}), frozenset({"1"}), frozenset({"2"})]
    trace = n.states_trace("a")
    assert trace[0] == frozenset({"p", "r"})                      # ε-closure of the start
    assert trace[1] == frozenset({"p", "q", "r"})
    with pytest.raises(ValueError):
        d.states_trace("c")


def test_run_object(d, n):
    r = d.run("aaa")
    assert r.accepted and r.path() == "0 → 1 → 2 → 0 → accept"
    assert str(d.run("aa")) == "0 → 1 → 2 → reject"
    bad = d.run("ac")
    assert not bad.accepted and "alphabet" in bad.error
    assert "{p,r}" in n.run("a").path()


def test_run_on_partial_dfa_shows_the_dead_end(messy):
    r = messy.run("aa")
    assert not r.accepted and r.configurations[-1] == frozenset()


def test_execution_trace_dfa(d, messy):
    assert d.execution_trace("aab") == [("0", "a", "1"), ("1", "a", "2"), ("2", "b", "2")]
    assert messy.execution_trace("abz"[:2]) == [("0", "a", "1"), ("1", "b", "2")]
    assert messy.execution_trace("bbb") == [("0", "b", "4"), ("4", "b", "4"), ("4", "b", "4")]
    assert d.execution_trace("") == []


def test_execution_trace_stops_on_missing_transition(messy):
    assert messy.execution_trace("aa") == [("0", "a", "1")]


def test_execution_trace_nfa(n):
    steps = n.execution_trace("ab")
    assert steps[0] == (frozenset({"p", "r"}), "a", frozenset({"p", "q", "r"}))
    assert steps[1][2] == frozenset({"q"})
