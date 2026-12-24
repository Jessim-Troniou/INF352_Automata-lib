"""Complement of a DFA (item 22)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from automata.fa.dfa import DFA

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class ComplementMixin:
    """``complement`` (complete first, then swap final and non-final states)."""

    def complement(self, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of Σ* ∖ L (over the alphabet of the automaton).

        A frequent mistake is to forget the completion: without the sink state the
        words that block the automaton would wrongly be rejected by the complement
        too.  ``minify=True`` minimises the result.

        Complexity
        ----------
        O(|Q|·|Σ|).
        """
        full = self.complete()
        flipped = DFA.complement(full, minify=False)
        return flipped.minimize(keep_original_names=retain_names) if minify else flipped
