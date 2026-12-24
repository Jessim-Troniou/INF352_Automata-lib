"""Induced sub-automaton (item 19)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Iterable

from ...utils import State

if TYPE_CHECKING:
    from ..base import ExtendedFA


class SubautomatonMixin:
    """Restriction of an automaton to a set of states."""

    def induced_subautomaton(self, states: Iterable[State]) -> ExtendedFA:
        """Return the sub-automaton induced by ``states`` (a new object).

        Only transitions between kept states survive; the result of a DFA may be
        partial.  The initial state must be kept.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        keep = frozenset(states)
        unknown = keep - frozenset(self.states)
        if unknown:
            raise ValueError("unknown states: %r" % (sorted(map(str, unknown)),))
        if self._initial() not in keep:
            raise ValueError("the initial state must belong to the sub-automaton")
        return self._restrict(keep)
