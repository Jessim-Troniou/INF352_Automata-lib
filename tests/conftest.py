"""Shared fixtures: the automata of the project documentation and a few special cases."""
import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def d():
    """DFA on {a,b}: number of a's is a multiple of 3."""
    return ExtendedDFA(
        states={"0", "1", "2"}, input_symbols={"a", "b"},
        transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "2", "b": "1"},
                     "2": {"a": "0", "b": "2"}},
        initial_state="0", final_states={"0"})


@pytest.fixture
def e():
    """DFA on {a,b}: number of b's is even."""
    return ExtendedDFA(
        states={"p", "q"}, input_symbols={"a", "b"},
        transitions={"p": {"a": "p", "b": "q"}, "q": {"a": "q", "b": "p"}},
        initial_state="p", final_states={"p"})


@pytest.fixture
def n():
    """NFA with an ε-transition (language: a*  ∪  a+ b* ... see tests)."""
    return ExtendedNFA(
        states={"p", "q", "r"}, input_symbols={"a", "b"},
        transitions={"p": {"a": {"p", "q"}, "": {"r"}}, "q": {"b": {"q"}}, "r": {"a": {"r"}}},
        initial_state="p", final_states={"q", "r"})


@pytest.fixture
def messy():
    """Partial DFA with an unreachable state (3) and a dead state (4)."""
    return ExtendedDFA(
        states={"0", "1", "2", "3", "4"}, input_symbols={"a", "b"},
        transitions={"0": {"a": "1", "b": "4"}, "1": {"b": "2"}, "2": {"a": "2"},
                     "3": {"a": "2"}, "4": {"a": "4", "b": "4"}},
        initial_state="0", final_states={"2"}, allow_partial=True)


@pytest.fixture
def empty_dfa():
    """Complete DFA of the empty language."""
    return ExtendedDFA(states={"s"}, input_symbols={"a", "b"},
                       transitions={"s": {"a": "s", "b": "s"}}, initial_state="s",
                       final_states=set())
