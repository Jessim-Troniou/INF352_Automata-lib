"""Cycle detection, empty-language and finite-language tests (items 11-14)."""
from __future__ import annotations

from typing import Dict, Iterable, Tuple

from automata.fa.dfa import DFA

from ...utils import EPSILON, State, sorted_states
from .scc import tarjan_components

_GREY, _BLACK = 1, 2


def contains_cycle(adjacency: Dict[State, Tuple[State, ...]], roots: Iterable[State]) -> bool:
    """Three-colour DFS: a back edge (towards a *grey* node) reveals a cycle.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    color: Dict[State, int] = {}
    for root in roots:
        if root in color:
            continue
        color[root] = _GREY
        stack = [(root, iter(adjacency[root]))]
        while stack:
            node, successors = stack[-1]
            for nxt in successors:
                state = color.get(nxt)
                if state == _GREY:
                    return True
                if state is None:
                    color[nxt] = _GREY
                    stack.append((nxt, iter(adjacency[nxt])))
                    break
            else:
                color[node] = _BLACK
                stack.pop()
    return False


class CycleMixin:
    """Cycles and the two classical language decisions."""

    def has_cycle(self) -> bool:
        """Return ``True`` iff the transition graph contains a cycle (loops included).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return contains_cycle(self._adjacency(), sorted_states(self.states))

    def has_cycle_from(self, state: State) -> bool:
        """Return ``True`` iff a cycle is reachable from ``state``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        return contains_cycle(self._adjacency(), [state])

    def is_empty(self) -> bool:
        """Decide whether the language is empty: no accessible state is final.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if isinstance(self, DFA):
            return self.isempty()
        return not (self.accessible_states() & self._finals())

    def is_finite(self) -> bool:
        """Decide whether the language is finite.

        It is infinite iff, among the *useful* states, a cycle uses at least one
        non-epsilon edge (a pure epsilon-cycle produces no new word).  Such a
        cycle exists iff some non-epsilon edge joins two states of the same
        strongly connected component of the useful sub-graph.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if isinstance(self, DFA):
            return self.isfinite()
        useful = self.useful_states()
        if not useful:
            return True
        graph = {q: tuple(n for n in succ if n in useful)
                 for q, succ in self._adjacency().items() if q in useful}
        index = {q: i for i, comp in enumerate(tarjan_components(graph)) for q in comp}
        for p, label, q in self._symbolic_edges():
            if p in useful and q in useful and index[p] == index[q] and label != EPSILON:
                return False
        return True
