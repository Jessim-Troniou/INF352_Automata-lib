"""Breadth-first and depth-first traversals (items 1-2)."""
from __future__ import annotations

from collections import deque
from typing import List, Optional

from ...utils import State


class TraversalMixin:
    """BFS / DFS visit orders, neighbours are always taken in sorted order."""

    def bfs(self, start: Optional[State] = None) -> List[State]:
        """Return the states in breadth-first order from ``start`` (default: initial).

        A queue explores the graph level by level.

        Complexity
        ----------
        O(|Q| + |E|) after sorting adjacency lists for deterministic visits.
        """
        start = self._initial() if start is None else start
        self._check_state(start)
        graph = self._adjacency()
        order, seen, queue = [], {start}, deque([start])
        while queue:
            q = queue.popleft()
            order.append(q)
            for nxt in graph[q]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return order

    def dfs(self, start: Optional[State] = None, recursive: bool = False) -> List[State]:
        """Return the states in depth-first (pre-)order from ``start``.

        ``recursive=False`` uses an explicit stack, ``recursive=True`` plain
        recursion; both return the same order.

        Complexity
        ----------
        O(|Q| + |E|) after sorting adjacency lists for deterministic visits.
        """
        start = self._initial() if start is None else start
        self._check_state(start)
        graph = self._adjacency()
        order: List[State] = []
        if recursive:
            seen = set()

            def visit(q: State) -> None:
                seen.add(q)
                order.append(q)
                for nxt in graph[q]:
                    if nxt not in seen:
                        visit(nxt)

            visit(start)
            return order
        seen = set()
        stack = [start]
        while stack:
            q = stack.pop()
            if q in seen:
                continue
            seen.add(q)
            order.append(q)
            for nxt in reversed(graph[q]):
                if nxt not in seen:
                    stack.append(nxt)
        return order
