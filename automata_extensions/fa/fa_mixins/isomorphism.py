"""Isomorphism of automata (item 26): a state renaming that preserves everything."""
from __future__ import annotations

from collections import Counter
from typing import Dict, Optional

from ...utils import State, ensure_extended, sorted_states


class IsomorphismMixin:
    """``isomorphism_to`` and ``is_isomorphic_to``."""

    def isomorphism_to(self, other) -> Optional[Dict[State, State]]:
        """Return a bijection ``self.states -> other.states`` or ``None``.

        States are matched following a BFS order from the initial state; for each
        state, candidates are pruned by finality and degree profile and checked for
        consistency with the states already matched (backtracking).  For a DFA the
        initial state forces the mapping of all reachable states only.

        Complexity
        ----------
        Backtracking can be factorial for NFAs and for unreachable components
        of DFAs. For accessible DFAs only one mapping can succeed.
        """
        other = ensure_extended(other)
        edges_a, edges_b = set(self._symbolic_edges()), set(other._symbolic_edges())
        if (len(self.states) != len(other.states) or len(edges_a) != len(edges_b)
                or frozenset(self.input_symbols) != frozenset(other.input_symbols)
                or len(self._finals()) != len(other._finals())):
            return None
        out_a, in_a = self._profiles(edges_a)
        out_b, in_b = self._profiles(edges_b)
        order = self.bfs()
        order.extend(sorted_states(self.states.difference(order)))
        candidates = sorted_states(other.states)
        mapping: Dict[State, State] = {}
        inverse: Dict[State, State] = {}

        def consistent(p: State, c: State) -> bool:
            if (p in self._finals()) != (c in other._finals()):
                return False
            if (p == self._initial()) != (c == other._initial()):
                return False
            if Counter(a for a, _ in out_a[p]) != Counter(a for a, _ in out_b[c]):
                return False
            if Counter(a for a, _ in in_a[p]) != Counter(a for a, _ in in_b[c]):
                return False
            loops_a = {a for a, q in out_a[p] if q == p}
            loops_b = {a for a, q in out_b[c] if q == c}
            if loops_a != loops_b:
                return False
            seen_out = {(a, mapping[q]) for a, q in out_a[p] if q in mapping}
            if seen_out != {(a, q) for a, q in out_b[c] if q in inverse}:
                return False
            seen_in = {(a, mapping[q]) for a, q in in_a[p] if q in mapping}
            return seen_in == {(a, q) for a, q in in_b[c] if q in inverse}

        def search(i: int) -> bool:
            if i == len(order):
                return True
            p = order[i]
            for c in candidates:
                if c in inverse or not consistent(p, c):
                    continue
                mapping[p], inverse[c] = c, p
                if search(i + 1):
                    return True
                del mapping[p], inverse[c]
            return False

        return dict(mapping) if search(0) else None

    @staticmethod
    def _profiles(edges):
        """Group outgoing and incoming labelled neighbours for state matching."""
        out, inc = {}, {}
        for p, a, q in edges:
            out.setdefault(p, []).append((a, q))
            inc.setdefault(q, []).append((a, p))

        class _Default(dict):
            def __missing__(self, key):
                """Return an empty neighbourhood without inserting a dictionary entry."""
                return []

        return _Default(out), _Default(inc)

    def is_isomorphic_to(self, other) -> bool:
        """Return ``True`` iff the two automata are equal up to a renaming of states.

        Stronger than language equivalence: the structure must be identical.

        Complexity
        ----------
        Same as :meth:`isomorphism_to`.
        """
        return self.isomorphism_to(other) is not None
