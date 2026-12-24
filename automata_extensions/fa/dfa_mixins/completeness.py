"""Completeness of a DFA (items 20, 21)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from automata.fa.dfa import DFA

from ...utils import State, fresh_state

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class CompletenessMixin:
    """``is_complete`` and ``complete``."""

    def is_complete(self) -> bool:
        """Return ``True`` iff every state has a transition for every letter.

        Complexity
        ----------
        O(|Q|·|Σ|).
        """
        return all(a in self.transitions[q] for q in self.states for a in self.input_symbols)

    def complete(self, trap_state: Optional[State] = None) -> ExtendedDFA:
        """Return an equivalent complete DFA: add a sink state for the missing transitions.

        Returns ``self`` when it is already complete (automata are immutable).

        Complexity
        ----------
        O(|Q|·|Σ|).
        """
        if self.is_complete():
            return self
        trap = fresh_state(self.states, "sink") if trap_state is None else trap_state
        if trap in self.states:
            raise ValueError("the trap state %r already exists" % (trap,))
        return DFA.to_complete(self, trap_state=trap)
