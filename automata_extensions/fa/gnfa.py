"""ExtendedGNFA: structural algorithms and drawings on a generalised NFA.

The labels of a GNFA are regular expressions, so algorithms that need *letters*
(simulation, determinisation, ...) raise ``NotImplementedError``.  ``to_regex`` is the
original one of automata-lib.
"""
from __future__ import annotations

from typing import List

from automata.fa.gnfa import GNFA

from ..utils import sorted_states, state_key
from .base import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """Generalised NFA with the graph algorithms of the project."""

    def _edges(self) -> List[tuple]:
        """Return triples containing the source, label and target of each edge."""
        edges = []
        for p in sorted_states(self.states):
            row = self.transitions.get(p, {})
            for q in sorted(row, key=state_key):
                label = row[q]
                if label is not None:
                    edges.append((p, str(label), q))
        return edges

    def _initial(self):
        """Return the state at which a run starts."""
        return self.initial_state

    def _finals(self):
        """Return an immutable set of accepting states."""
        return frozenset([self.final_state])

    def _symbolic_edges(self):
        """Reject letter-based operations on regular-expression labels."""
        raise NotImplementedError("this algorithm needs letter-labelled edges (DFA/NFA), "
                                  "not the regex labels of a GNFA")

    def _restrict(self, keep):
        """Build the subautomaton on the selected states, keeping internal edges."""
        if self.final_state not in keep:
            raise ValueError("the final state must be kept in a GNFA sub-automaton")
        table = {p: {q: lab for q, lab in self.transitions.get(p, {}).items() if q in keep}
                 for p in keep}
        return ExtendedGNFA(states=frozenset(keep), input_symbols=self.input_symbols,
                            transitions=table, initial_state=self.initial_state,
                            final_state=self.final_state)

    def trim(self) -> "ExtendedGNFA":
        """Keep useful states and the two mandatory endpoints.

        For an empty language both endpoints remain disconnected. Restricting
        the original transitions cannot introduce a new accepting path.
        """
        keep = self.useful_states() | {self.initial_state, self.final_state}
        return self._restrict(keep)

    def to_regex(self) -> str | None:
        """Library conversion (state elimination), kept untouched.

        Complexity
        ----------
        O(|Q|^3) regex operations.
        """
        return GNFA.to_regex(self)
