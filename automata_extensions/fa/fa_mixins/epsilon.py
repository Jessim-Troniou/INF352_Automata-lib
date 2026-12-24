"""Epsilon-closures and epsilon-transition removal (items 34 and 37)."""
from __future__ import annotations

from typing import TYPE_CHECKING, FrozenSet, Iterable

from ...utils import EPSILON, State, make_nfa

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA
    from ..nfa import ExtendedNFA


class EpsilonMixin:
    """ε-closure of a state or of a set of states; ε-free equivalent automaton."""

    def epsilon_closure_of_set(self, states: Iterable[State]) -> FrozenSet[State]:
        """Return all states reachable from ``states`` using ε-transitions only.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        states = list(states)
        for q in states:
            self._check_state(q)
        return self._close(states, self._transition_table())

    def epsilon_closure(self, state: State) -> FrozenSet[State]:
        """Return the ε-closure of one state (the state itself included).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.epsilon_closure_of_set([state])

    def remove_epsilon_transitions(self) -> ExtendedDFA | ExtendedNFA:
        """Return an equivalent automaton without ε-transitions.

        Propagation through closures: ``p -a-> q`` whenever ``r -a-> q`` for some
        ``r`` in ``ε-closure(p)``; ``p`` becomes final when its closure contains a
        final state.  The states are unchanged.

        Complexity
        ----------
        O(|Q| · (|Q| + |E|)).
        """
        if all(label != EPSILON for _p, label, _q in self._symbolic_edges()):
            return self
        table = self._transition_table()
        finals = self._finals()
        edges = {}
        new_finals = set()
        for p in self.states:
            closure = self._close([p], table)
            if closure & finals:
                new_finals.add(p)
            for r in closure:
                for a, targets in table[r].items():
                    if a != EPSILON:
                        edges.setdefault(p, {}).setdefault(a, set()).update(targets)
        return make_nfa(self.states, self.input_symbols, edges, self._initial(), new_finals)
