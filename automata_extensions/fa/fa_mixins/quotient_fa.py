"""Quotients by a word (items 47 and 48): ``w⁻¹L`` and ``L w⁻¹``."""
from __future__ import annotations

from typing import TYPE_CHECKING, Union, Sequence

from ...utils import EPSILON, fresh_state, nfa_from_edges, to_symbols

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class QuotientMixin:
    """Generic (NFA-valued) quotients; the DFA class overrides them with DFA-valued ones."""

    def left_quotient_word(self, word: Union[str, Sequence[str]]) -> ExtendedNFA:
        """Return an automaton for ``{u : w·u ∈ L}``.

        Read ``w`` to find the set S of reachable states, then start from S (a fresh
        initial state with ε-edges to each state of S).

        Complexity
        ----------
        O(|w| · (|Q| + |E|)).
        """
        start = fresh_state(self.states, "start")
        try:
            reached = self.states_trace(to_symbols(word))[-1]
        except ValueError:
            reached = frozenset()
        edges = list(self._symbolic_edges()) + [(start, EPSILON, s) for s in reached]
        return nfa_from_edges(set(self.states) | {start}, self.input_symbols, edges, start,
                              self._finals())

    def right_quotient_word(self, word: Union[str, Sequence[str]]) -> ExtendedNFA:
        """Return an automaton for ``{u : u·w ∈ L}``, by duality with the left quotient.

        ``L w⁻¹ = ((w^R)⁻¹ L^R)^R``: reverse the automaton, take the left quotient by
        the reversed word, reverse again.

        Complexity
        ----------
        O(|w| · (|Q| + |E|)).
        """
        mirrored = tuple(reversed(to_symbols(word)))
        return self.reverse().left_quotient_word(mirrored).reverse()
