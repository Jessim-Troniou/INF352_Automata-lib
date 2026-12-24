"""Mirror image of a language (item 36)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Set

from ...utils import EPSILON, State, Symbol, fresh_state, make_nfa

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class ReverseMixin:
    """``reverse``."""

    def reverse(self) -> ExtendedNFA:
        """Return an NFA recognising the mirror language ``{w^R : w ∈ L}``.

        Every edge is flipped, the old initial state becomes the only final state
        and the old final states become initial; when there are several of them a
        fresh initial state with ε-edges is added.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        table: Dict[State, Dict[Symbol, Set[State]]] = {q: {} for q in self.states}
        for p, a, q in self._symbolic_edges():
            table[q].setdefault(a, set()).add(p)
        finals = self._finals()
        states = set(self.states)
        if len(finals) == 1:
            start = next(iter(finals))
        else:
            start = fresh_state(states, "init")
            states.add(start)
            table[start] = {EPSILON: set(finals)} if finals else {}
        return make_nfa(states, self.input_symbols, table, start, {self._initial()})
