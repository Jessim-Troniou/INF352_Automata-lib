"""Ordering, naming and factory helpers (no dependence on the extension classes).

Conventions
-----------
* ``EPSILON`` is the empty string, exactly as in automata-lib (``''`` keys of
  an NFA transition table are epsilon-transitions).
* Every function that builds an automaton returns *new* immutable objects.
"""
from __future__ import annotations

from typing import (Any, Dict, FrozenSet, Hashable, Iterable, List, Mapping,
                    Sequence, Tuple, Union)

EPSILON = ""
State = Hashable
Symbol = str
_Word = Union[str, Tuple[Symbol, ...]]


def _empty_word(alphabet: Iterable[Symbol]) -> _Word:
    """Use a tuple whenever concatenating labels could erase token boundaries."""
    return "" if all(len(symbol) == 1 for symbol in alphabet) else ()


def _append_symbol(word: _Word, symbol: Symbol) -> _Word:
    """Extend a representative by exactly one letter or token."""
    return word + symbol if isinstance(word, str) else word + (symbol,)


def state_key(state: Any) -> Tuple[int, Any]:
    """Return a total-order key usable on heterogeneous states.

    Strings, numbers, tuples and (nested) frozensets are all comparable, and the
    order never depends on hash randomisation, so outputs are reproducible.

    Complexity
    ----------
    O(size of the state).
    """
    if isinstance(state, (bool, int, float)):
        return (0, state)
    if isinstance(state, str):
        return (1, state)
    if isinstance(state, tuple):
        return (2, tuple(state_key(s) for s in state))
    if isinstance(state, (frozenset, set)):
        return (3, tuple(sorted(state_key(s) for s in state)))
    return (4, repr(state))


def sorted_states(states: Iterable[State]) -> List[State]:
    """Sort states with :func:`state_key` (deterministic order).

    Complexity
    ----------
    O(n log n).
    """
    return sorted(states, key=state_key)


def state_label(state: Any) -> str:
    """Human readable name of a state (``{a,b}`` for frozensets).

    Complexity
    ----------
    O(size of the state).
    """
    if isinstance(state, (frozenset, set)):
        return "{" + ",".join(state_label(s) for s in sorted_states(state)) + "}"
    if isinstance(state, tuple):
        return "(" + ",".join(state_label(s) for s in state) + ")"
    return str(state)


def symbol_label(symbol: Symbol) -> str:
    """Display form of a symbol (epsilon is shown as the Greek letter).

    Complexity
    ----------
    O(1).
    """
    return "ε" if symbol == EPSILON else str(symbol)


def fresh_state(taken: Iterable[State], base: str = "sink") -> str:
    """Return a state name built from ``base`` that is not in ``taken``.

    Complexity
    ----------
    O(number of names tried).
    """
    taken = set(taken)
    candidate, i = base, 0
    while candidate in taken:
        i += 1
        candidate = "%s_%d" % (base, i)
    return candidate


def target_set(value: Any) -> FrozenSet[State]:
    """Normalise the value of an NFA transition into a frozenset of states.

    A bare string is read as *one* state (automata-lib examples often write
    ``{'a': '2'}`` instead of ``{'a': {'2'}}``).

    Complexity
    ----------
    O(size of the value).
    """
    if isinstance(value, (str, bytes)):
        return frozenset([value])
    try:
        return frozenset(value)
    except TypeError:
        return frozenset([value])


def to_symbols(word: Union[str, Sequence[Symbol]]) -> Tuple[Symbol, ...]:
    """Turn a word (a string or a sequence of symbols) into a tuple of symbols.

    Complexity
    ----------
    O(|word|).
    """
    return tuple(word)


def make_dfa(states: Iterable[State], input_symbols: Iterable[Symbol],
             transitions: Mapping[State, Mapping[Symbol, State]],
             initial_state: State, final_states: Iterable[State]):
    """Build an :class:`ExtendedDFA` (partial if some transition is missing).

    Complexity
    ----------
    O(|Q| · |Σ|).
    """
    from ..fa.dfa import ExtendedDFA

    states = frozenset(states)
    alphabet = frozenset(input_symbols)
    table: Dict[State, Dict[Symbol, State]] = {
        q: dict(transitions.get(q, {})) for q in states}
    partial = any(frozenset(row) != alphabet for row in table.values())
    return ExtendedDFA(states=states, input_symbols=alphabet, transitions=table,
                       initial_state=initial_state,
                       final_states=frozenset(final_states) & states,
                       allow_partial=partial)


def make_nfa(states: Iterable[State], input_symbols: Iterable[Symbol],
             transitions: Mapping[State, Mapping[Symbol, Iterable[State]]],
             initial_state: State, final_states: Iterable[State]):
    """Build an :class:`ExtendedNFA` (epsilon is the key ``''``).

    Complexity
    ----------
    O(|Q| + |E|).
    """
    from ..fa.nfa import ExtendedNFA

    states = frozenset(states)
    table = {q: {a: frozenset(ps) for a, ps in transitions.get(q, {}).items() if ps}
             for q in states}
    return ExtendedNFA(states=states,
                       input_symbols=frozenset(input_symbols) - {EPSILON},
                       transitions=table, initial_state=initial_state,
                       final_states=frozenset(final_states) & states)


def ensure_extended(fa: Any):
    """Return ``fa`` as an Extended automaton (plain automata-lib DFA/NFA are converted).

    Complexity
    ----------
    O(|Q| + |E|) for a plain library automaton, O(1) otherwise.
    """
    from ..fa.base import ExtendedFA

    if isinstance(fa, ExtendedFA):
        return fa
    name = type(fa).__name__
    if name == "DFA":
        return make_dfa(fa.states, fa.input_symbols, fa.transitions,
                        fa.initial_state, fa.final_states)
    if name == "NFA":
        return make_nfa(fa.states, fa.input_symbols,
                        {q: {a: target_set(t) for a, t in row.items()}
                         for q, row in fa.transitions.items()},
                        fa.initial_state, fa.final_states)
    raise TypeError("unsupported automaton type: %s" % name)


def nfa_from_edges(states: Iterable[State], input_symbols: Iterable[Symbol],
                   edges: Iterable[Tuple[State, Symbol, State]],
                   initial_state: State, final_states: Iterable[State]):
    """Build an :class:`ExtendedNFA` from a list of ``(source, symbol, target)`` edges.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    states = list(states)
    table: Dict[State, Dict[Symbol, set]] = {q: {} for q in states}
    for p, a, q in edges:
        table[p].setdefault(a, set()).add(q)
    return make_nfa(states, input_symbols, table, initial_state, final_states)
