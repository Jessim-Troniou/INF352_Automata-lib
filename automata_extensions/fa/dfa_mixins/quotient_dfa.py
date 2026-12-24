"""DFA-valued quotients by a word (items 47, 48)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Sequence, Union

from ...utils import make_dfa, to_symbols

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class DFAQuotientMixin:
    """``left_quotient_word`` / ``right_quotient_word`` returning a DFA."""

    def _delta_word(self, state, word):
        """Follow a word from a specified state or return None on a missing edge."""
        for a in word:
            state = self.transitions[state].get(a)
            if state is None:
                return None
        return state

    def left_quotient_word(self, word: Union[str, Sequence[str]]) -> ExtendedDFA:
        """Return the DFA of ``{u : w·u ∈ L}``: same transitions, new initial state δ(q0, w).

        Complexity
        ----------
        O(|w| + |Q| + |E|).
        """
        symbols = to_symbols(word)
        target = (self._delta_word(self.initial_state, symbols)
                  if all(a in self.input_symbols for a in symbols) else None)
        if target is None:
            return make_dfa({self.initial_state}, self.input_symbols,
                            {self.initial_state: {}}, self.initial_state, set())
        return self._requotient(target)

    def _requotient(self, target):
        """Start at the new initial state and discard unreachable states."""
        keep = self.reachable_states(target)
        table = {q: {a: p for a, p in self.transitions[q].items() if p in keep} for q in keep}
        return make_dfa(keep, self.input_symbols, table, target, set(self.final_states) & keep)

    def right_quotient_word(self, word: Union[str, Sequence[str]]) -> ExtendedDFA:
        """Return the DFA of ``{u : u·w ∈ L}``: a state is final iff reading ``w`` from it
        reaches a final state.

        Complexity
        ----------
        O(|Q| · |w|).
        """
        symbols = to_symbols(word)
        valid = all(a in self.input_symbols for a in symbols)
        finals = set()
        if valid:
            for q in self.states:
                end = self._delta_word(q, symbols)
                if end is not None and end in self.final_states:
                    finals.add(q)
        return make_dfa(self.states, self.input_symbols, self.transitions,
                        self.initial_state, finals)
