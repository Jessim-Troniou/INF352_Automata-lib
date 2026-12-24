"""Determinism test (item 33)."""
from __future__ import annotations

from collections import Counter

from ...utils import EPSILON


class DeterminismMixin:
    """``is_deterministic``."""

    def is_deterministic(self) -> bool:
        """Return ``True`` iff there is no ε-edge and at most one edge per (state, letter).

        Complexity
        ----------
        O(|E|).
        """
        seen = Counter()
        for p, label, _q in self._symbolic_edges():
            if label == EPSILON:
                return False
            seen[(p, label)] += 1
            if seen[(p, label)] > 1:
                return False
        return True
