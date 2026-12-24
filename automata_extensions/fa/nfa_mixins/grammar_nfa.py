"""Regular grammar → NFA (item 55)."""
from __future__ import annotations

from ...grammar import Grammar


class GrammarNFAMixin:
    """``from_grammar`` and ``from_grammar_string``."""

    @classmethod
    def from_grammar(cls, grammar: Grammar):
        """Return the NFA of a right- or left-linear :class:`Grammar`.

        Complexity
        ----------
        O(total length of the rules).
        """
        return grammar.to_nfa()

    @classmethod
    def from_grammar_string(cls, text: str):
        """Return the NFA of a grammar written as ``"S -> aS | b"`` (one group per line).

        Complexity
        ----------
        O(total length of the rules).
        """
        return Grammar.from_string(text).to_nfa()
