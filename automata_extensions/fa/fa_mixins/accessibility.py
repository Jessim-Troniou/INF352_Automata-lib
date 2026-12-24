"""Accessible / co-accessible / useful states and trimming."""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Dict, FrozenSet, Iterable, Tuple

from ...utils import State

if TYPE_CHECKING:
    from ..base import ExtendedFA


def explore(starts: Iterable[State], adjacency: Dict[State, Tuple[State, ...]]) -> FrozenSet[State]:
    """Breadth-first closure of ``starts`` under ``adjacency``.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    seen = set(starts)
    queue = deque(seen)
    while queue:
        q = queue.popleft()
        for nxt in adjacency[q]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return frozenset(seen)


class AccessibilityMixin:
    """Items 3-9 and 17 of the project."""

    def reachable_states(self, state: State) -> FrozenSet[State]:
        """Return the states reachable from ``state`` (``state`` included).

        Complexity
        ----------
        O(|Q| + |E|).

        References
        ----------
        Hopcroft, Motwani & Ullman, *Introduction to Automata Theory*.
        """
        self._check_state(state)
        return explore([state], self._adjacency())

    def accessible_states(self) -> FrozenSet[State]:
        """Return the states reachable from the initial state.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return explore([self._initial()], self._adjacency())

    def is_accessible(self, state: State) -> bool:
        """Return ``True`` iff ``state`` is reachable from the initial state.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet[State]:
        """Return the states from which a final state is reachable.

        Traversal of the *reversed* graph starting from the final states.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return explore(self._finals(), self._reverse_adjacency())

    def is_coaccessible(self, state: State) -> bool:
        """Return ``True`` iff a final state can be reached from ``state``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet[State]:
        """Return accessible ∩ co-accessible states.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.accessible_states() & self.coaccessible_states()

    def is_trim(self) -> bool:
        """Return ``True`` iff every state is useful.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.useful_states() == frozenset(self.states)

    def trim(self) -> ExtendedFA:
        """Return the automaton restricted to its useful states (new object).

        When the language is empty no state is useful; by convention the initial
        state alone is kept, so the result is still a valid automaton.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        keep = set(self.useful_states()) or {self._initial()}
        return self._restrict(frozenset(keep))
