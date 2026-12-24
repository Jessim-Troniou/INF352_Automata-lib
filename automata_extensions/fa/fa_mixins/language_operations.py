"""Rational operations delegated to automata-lib, with mixed DFA/NFA operands."""
from __future__ import annotations

from typing import TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


def _as_nfa(fa) -> ExtendedNFA:
    """Adapt native or extended finite automata without changing either operand."""
    from ..nfa import ExtendedNFA

    if isinstance(fa, ExtendedNFA):
        return fa
    if isinstance(fa, DFA):
        return ExtendedNFA.from_dfa(fa)
    if isinstance(fa, NFA):
        return ExtendedNFA(**fa.input_parameters)
    raise NotImplementedError("letter-labelled transitions require a DFA or NFA")


class LanguageOperationsMixin:
    """Union, concatenation, star and shuffle returning an NFA (never touching ``self``)."""

    def union(self, other, **_ignored) -> ExtendedNFA:
        """Return an NFA for ``L(self) ∪ L(other)``: a new initial state with two ε-edges.

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|).
        """
        return NFA.union(_as_nfa(self), _as_nfa(other))

    def concatenation(self, other) -> ExtendedNFA:
        """Return an NFA for ``L(self)·L(other)``: ε-edges from the finals of ``self``.

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|).
        """
        return NFA.concatenate(_as_nfa(self), _as_nfa(other))

    def kleene_star(self) -> ExtendedNFA:
        """Return an NFA for ``L*``: a new initial and final state looping through ``self``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return NFA.kleene_star(_as_nfa(self))

    def shuffle(self, other) -> ExtendedNFA:
        """Return an NFA for the shuffle (interleaving) of the two languages.

        The native product advances one component at a time, including ε-moves.
        Its size is O(n1*n2 + n1*m2 + n2*m1) for ni states and mi transitions.
        """
        return NFA.shuffle_product(_as_nfa(self), _as_nfa(other))
