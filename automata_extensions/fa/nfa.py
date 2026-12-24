"""ExtendedNFA = NFA mixins + ExtendedFA + the library NFA."""
from __future__ import annotations

from typing import List

from automata.fa.nfa import NFA

from ..utils import make_nfa, sorted_states, state_key, target_set
from .base import ExtendedFA
from .nfa_mixins import (DeterminizationMixin, DeterminizedServicesMixin, GrammarNFAMixin,
                         ThompsonMixin)


class ExtendedNFA(DeterminizationMixin, ThompsonMixin, GrammarNFAMixin, DeterminizedServicesMixin,
                  ExtendedFA, NFA):
    """A (possibly ε-) non-deterministic automaton with the algorithms of the project."""

    def _edges(self) -> List[tuple]:
        """Return triples containing the source, label and target of each edge."""
        edges = []
        for q in sorted_states(self.states):
            row = self.transitions.get(q, {})
            for a in sorted(row, key=state_key):
                for p in sorted_states(target_set(row[a])):
                    edges.append((q, a, p))
        return edges

    def _restrict(self, keep):
        # automata-lib permits states with no outgoing row.
        """Build the subautomaton on the selected states, keeping internal edges."""
        table = {
            q: {a: target_set(t) & keep for a, t in self.transitions.get(q, {}).items()}
            for q in keep
        }
        return make_nfa(keep, self.input_symbols, table, self.initial_state,
                        set(self.final_states) & set(keep))
