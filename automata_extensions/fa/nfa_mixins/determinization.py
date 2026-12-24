"""Subset construction (items 35, 52)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from automata.fa.nfa import NFA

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
        Precompute all ε-closures, then visit r reachable subsets, r ≤ 2^|Q|.
        See docs/ALGORITHMES.md for the bound including closure unions.

        References
        ----------
        Rabin & Scott, 1959.
        """
        from ..dfa import ExtendedDFA

        partial = ExtendedDFA.from_nfa(self, retain_names=True, minify=False)
        return partial.complete(trap_state=frozenset())

    def to_dfa(self) -> ExtendedDFA:
        """Alias of :meth:`determinize` (a DFA returns itself).

        Complexity
        ----------
        Same as :meth:`determinize`.
        """
        return self.determinize()

    def eliminate_lambda(self) -> ExtendedNFA:
        """Use the native ε-removal, including its pruning of unreachable states."""
        return NFA.eliminate_lambda(self)
