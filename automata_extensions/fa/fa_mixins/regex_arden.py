"""Automaton → regular expression with Arden's lemma (item 54)."""
from __future__ import annotations

from typing import Iterable, Optional

from ...equations import EquationSystem
from ...regex.ast import Regex
from ...utils import State


class ArdenMixin:
    """``equation_system`` and ``to_regex_arden``."""

    def equation_system(self) -> EquationSystem:
        """Return the system ``X_q = Σ a·X_p ∪ [q final]·ε`` of the automaton.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return EquationSystem.from_fa(self)

    def to_regex_arden(self, order: Optional[Iterable[State]] = None) -> Regex:
        """Return a regex obtained by solving the equation system with Arden's lemma.

        Complexity
        ----------
        O(|Q|^3) regex operations.
        """
        return self.equation_system().solve(order).regex
