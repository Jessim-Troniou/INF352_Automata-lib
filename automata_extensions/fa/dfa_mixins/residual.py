"""Left quotients of the language: residual automaton, Nerode classes (items 59, 60)."""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Dict, FrozenSet

from ...utils import State, make_dfa, state_key
from ...utils.common import _Word, _append_symbol, _empty_word

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class ResidualMixin:
    """Residuals ``u⁻¹L`` of a regular language."""

    def _residuals(self):
        """Return the residual DFA and a shortest word reaching each state."""
        m = self.minimize(keep_original_names=True)
        alphabet = sorted(m.input_symbols, key=state_key)
        names = {m.initial_state: "q0"}
        words = {"q0": _empty_word(alphabet)}
        queue = deque([m.initial_state])
        table: Dict[str, Dict[str, str]] = {}
        while queue:
            s = queue.popleft()
            row = {}
            for a in alphabet:
                t = m.transitions[s][a]
                if t not in names:
                    names[t] = "q%d" % len(names)
                    words[names[t]] = _append_symbol(words[names[s]], a)
                    queue.append(t)
                row[a] = names[t]
            table[names[s]] = row
        finals = {names[q] for q in names if q in m.final_states}
        dfa = make_dfa(names.values(), m.input_symbols, table, "q0", finals)
        return dfa, words

    def residual_automaton(self) -> ExtendedDFA:
        """Return the automaton whose states are the distinct left quotients ``u⁻¹L``.

        State ``qi`` stands for the residual of the i-th word found in
        length-lexicographic order; see :meth:`residual_words`.

        Complexity
        ----------
        Same as :meth:`minimize`.
        """
        return self._residuals()[0]

    def residual_words(self) -> Dict[str, _Word]:
        """Return ``{state name: shortest word u}`` such that the state is ``u⁻¹L``.

        Complexity
        ----------
        Partition refinement, then BFS and copies of the representative words.
        """
        return self._residuals()[1]

    def myhill_nerode_classes(self) -> Dict[_Word, FrozenSet[State]]:
        """Return ``{shortest word u: class of states reached by words equivalent to u}``.

        Two words are Nerode-equivalent when they have the same residual; each class
        of words corresponds to one class of equivalent states of the DFA.

        Complexity
        ----------
        O(|Q|^3 · |Σ|).
        """
        d = self.complete()
        alphabet = sorted(d.input_symbols, key=state_key)
        first_word = {d.initial_state: _empty_word(alphabet)}
        queue = deque([d.initial_state])
        while queue:
            s = queue.popleft()
            for a in alphabet:
                t = d.transitions[s][a]
                if t not in first_word:
                    first_word[t] = _append_symbol(first_word[s], a)
                    queue.append(t)
        result: Dict[_Word, FrozenSet[State]] = {}
        for cls in d.equivalence_classes():
            reached = [first_word[q] for q in cls if q in first_word]
            if reached:
                result[min(reached, key=lambda w: (len(w), w))] = cls
        return result
