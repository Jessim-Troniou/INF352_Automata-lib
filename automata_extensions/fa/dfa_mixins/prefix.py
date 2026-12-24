"""Prefix-closed languages (items 27, 28)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from ...utils import make_dfa

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class PrefixMixin:
    """``is_prefix_closed`` and ``prefix_closed_sublanguage``."""

    def is_prefix_closed(self) -> bool:
        """Return ``True`` iff every prefix of a word of L is in L.

        For a DFA this holds iff every *useful* state is final (the empty language
        is trivially prefix-closed).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.useful_states() <= frozenset(self.final_states)

    def prefix_closed_sublanguage(self) -> ExtendedDFA:
        """Return the DFA of the largest prefix-closed sublanguage.

        ``{w : every prefix of w is in L}``: keep only the final states and the
        transitions between them.  If the initial state is not final the result is
        the empty language.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if self.initial_state not in self.final_states:
            return make_dfa({self.initial_state}, self.input_symbols,
                            {self.initial_state: {}}, self.initial_state, set())
        keep = frozenset(self.final_states)
        return self.induced_subautomaton(keep)
