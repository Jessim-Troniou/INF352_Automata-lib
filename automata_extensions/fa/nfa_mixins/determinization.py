"""Subset construction (items 35, 52)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from collections import deque

from ...utils import make_dfa, state_key

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA
    from ..nfa import ExtendedNFA


class DeterminizationMixin:
    """``determinize`` / ``to_dfa`` / ``eliminate_lambda``."""

    def determinize(self) -> ExtendedDFA:
        """Return the complete DFA of the subset construction.

        The initial subset is the ε-closure of the initial state; from a subset S
        and a letter ``a`` the next subset is the ε-closure of the states reachable
        from S by ``a``.  Only reachable subsets are built (the empty subset acts as
        the sink when needed).  States are frozensets of NFA states.

        Complexity
        ----------
        O(r · |Σ| · (|Q| + |E|)) for r reachable subsets, r ≤ 2^|Q|.

        References
        ----------
        Rabin & Scott, 1959.
        """
        table = self._transition_table()
        alphabet = sorted(self.input_symbols, key=state_key)
        start = self._close([self._initial()], table)
        seen = {start}
        queue = deque([start])
        transitions = {}
        while queue:
            subset = queue.popleft()
            row = {}
            for a in alphabet:
                step = set()
                for q in subset:
                    step |= table[q].get(a, frozenset())
                nxt = self._close(step, table)
                row[a] = nxt
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
            transitions[subset] = row
        finals = {s for s in seen if s & self._finals()}
        return make_dfa(seen, self.input_symbols, transitions, start, finals)

    def to_dfa(self) -> ExtendedDFA:
        """Alias of :meth:`determinize` (a DFA returns itself).

        Complexity
        ----------
        Same as :meth:`determinize`.
        """
        return self.determinize()

    def eliminate_lambda(self) -> ExtendedNFA:
        """Wrapper over :meth:`remove_epsilon_transitions` (replaces the library version).

        Complexity
        ----------
        Same as :meth:`remove_epsilon_transitions`.
        """
        return self.remove_epsilon_transitions()
