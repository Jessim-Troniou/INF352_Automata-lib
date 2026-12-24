"""Strongly connected components (item 10): Tarjan's algorithm, iterative."""
from __future__ import annotations

from typing import Dict, FrozenSet, List, Tuple

from ...utils import State, sorted_states, state_key


def tarjan_components(adjacency: Dict[State, Tuple[State, ...]]) -> List[FrozenSet[State]]:
    """Return the strongly connected components of a directed graph.

    Tarjan's algorithm: a DFS numbers the nodes (``index``) and tracks the lowest
    number reachable (``low``); a node with ``low == index`` is the root of a
    component, popped from a stack.  The recursion is replaced by an explicit
    stack so deep automata cannot overflow Python's recursion limit.

    Complexity
    ----------
    O(|Q| + |E|).

    References
    ----------
    R. E. Tarjan, *Depth-first search and linear graph algorithms*, 1972.
    """
    index: Dict[State, int] = {}
    low: Dict[State, int] = {}
    on_stack = set()
    stack: List[State] = []
    components: List[FrozenSet[State]] = []
    counter = 0
    for root in sorted_states(adjacency):
        if root in index:
            continue
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        on_stack.add(root)
        work = [(root, iter(adjacency[root]))]
        while work:
            node, successors = work[-1]
            descended = False
            for nxt in successors:
                if nxt not in index:
                    index[nxt] = low[nxt] = counter
                    counter += 1
                    stack.append(nxt)
                    on_stack.add(nxt)
                    work.append((nxt, iter(adjacency[nxt])))
                    descended = True
                    break
                if nxt in on_stack:
                    low[node] = min(low[node], index[nxt])
            if descended:
                continue
            work.pop()
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[node])
            if low[node] == index[node]:
                component = set()
                while True:
                    member = stack.pop()
                    on_stack.discard(member)
                    component.add(member)
                    if member == node:
                        break
                components.append(frozenset(component))
    components.sort(key=lambda c: state_key(sorted_states(c)[0]))
    return components


class SCCMixin:
    """Strongly connected components of the transition graph."""

    def strongly_connected_components(self) -> List[FrozenSet[State]]:
        """Return the strongly connected components (list of frozensets, sorted).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return tarjan_components(self._adjacency())

    def is_strongly_connected(self) -> bool:
        """Return ``True`` iff the whole graph is one strongly connected component.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return len(self.strongly_connected_components()) == 1
