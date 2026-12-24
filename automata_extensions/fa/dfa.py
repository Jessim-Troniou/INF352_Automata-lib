"""ExtendedDFA = DFA mixins + ExtendedFA + the library DFA."""
from __future__ import annotations

from typing import List

from automata.fa.dfa import DFA

from ..utils import make_dfa, sorted_states, state_key
from .base import ExtendedFA
from .dfa_mixins import (ComplementMixin, CompletenessMixin, DFAQuotientMixin, MinimizationMixin,
                         PrefixMixin, ProductMixin, ResidualMixin, SyntacticMonoidMixin)


class ExtendedDFA(CompletenessMixin, ComplementMixin, MinimizationMixin, ProductMixin,
                  SyntacticMonoidMixin, ResidualMixin, PrefixMixin, DFAQuotientMixin,
                  ExtendedFA, DFA):
    """A deterministic automaton with the algorithms of the project."""

    # ---- graph hooks ---------------------------------------------------------
    def _edges(self) -> List[tuple]:
        """Return triples containing the source, label and target of each edge."""
        edges = []
        for q in sorted_states(self.states):
            row = self.transitions.get(q, {})
            for a in sorted(row, key=state_key):
                edges.append((q, a, row[a]))
        return edges

    def _is_dfa_class(self) -> bool:
        """Indicate whether each transition has a single deterministic target."""
        return True

    def _restrict(self, keep):
        """Build the subautomaton on the selected states, keeping internal edges."""
        table = {q: {a: p for a, p in self.transitions[q].items() if p in keep} for q in keep}
        return make_dfa(keep, self.input_symbols, table, self.initial_state,
                        set(self.final_states) & set(keep))

    def to_dfa(self) -> "ExtendedDFA":
        """A DFA is its own determinisation.

        Complexity
        ----------
        O(1).
        """
        return self
