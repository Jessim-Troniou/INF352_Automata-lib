"""Mirror image of a language (item 36)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from automata.fa.nfa import NFA

from .language_operations import _as_nfa

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class ReverseMixin:
    """``reverse``."""

    def reverse(self) -> ExtendedNFA:
        """Return an NFA recognising the mirror language ``{w^R : w ∈ L}``.

        Every edge is flipped, the old initial state becomes the only final state
        and a fresh initial state connects to the former final states by ε-edges.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return NFA.reverse(_as_nfa(self))
