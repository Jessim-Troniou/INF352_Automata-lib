"""Regular grammar → NFA (item 55)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from ...grammar import Grammar

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class GrammarNFAMixin:
    """``from_grammar`` and ``from_grammar_string``."""

    @classmethod
    def from_grammar(cls, grammar: Grammar) -> ExtendedNFA:
        """Return the NFA of a right- or left-linear :class:`Grammar`.

        Complexity
        ----------
        O(total length of the rules).
        """
        return grammar.to_nfa()

    @classmethod
    def from_grammar_string(cls, text: str) -> ExtendedNFA:
        """Return the NFA of a grammar written as ``"S -> aS | b"`` (one group per line).

        Complexity
        ----------
        O(total length of the rules).
        """
        return Grammar.from_string(text).to_nfa()
