"""Rational operations built directly with ε-edges (items 42, 45, 46) and shuffle."""
from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Set, Tuple

from ...utils import (EPSILON, State, Symbol, ensure_extended, make_nfa, nfa_from_edges)

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


def _tagged(fa, tag):
    """Copy of ``fa`` whose states are renamed ``(tag, q)`` so two automata never clash."""
    states = {(tag, q) for q in fa.states}
    edges = [((tag, p), a, (tag, q)) for p, a, q in fa._symbolic_edges()]
    return states, edges, (tag, fa._initial()), {(tag, f) for f in fa._finals()}


class LanguageOperationsMixin:
    """Union, concatenation, star and shuffle returning an NFA (never touching ``self``)."""

    def union(self, other, **_ignored) -> ExtendedNFA:
        """Return an NFA for ``L(self) ∪ L(other)``: a new initial state with two ε-edges.

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|).
        """
        other = ensure_extended(other)
        s1, e1, i1, f1 = _tagged(self, 1)
        s2, e2, i2, f2 = _tagged(other, 2)
        start = "start"
        edges = e1 + e2 + [(start, EPSILON, i1), (start, EPSILON, i2)]
        return nfa_from_edges(s1 | s2 | {start}, set(self.input_symbols) | set(other.input_symbols),
                              edges, start, f1 | f2)

    def concatenation(self, other) -> ExtendedNFA:
        """Return an NFA for ``L(self)·L(other)``: ε-edges from the finals of ``self``.

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|).
        """
        other = ensure_extended(other)
        s1, e1, i1, f1 = _tagged(self, 1)
        s2, e2, i2, f2 = _tagged(other, 2)
        edges = e1 + e2 + [(f, EPSILON, i2) for f in f1]
        return nfa_from_edges(s1 | s2, set(self.input_symbols) | set(other.input_symbols),
                              edges, i1, f2)

    def kleene_star(self) -> ExtendedNFA:
        """Return an NFA for ``L*``: a new initial and final state looping through ``self``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        s, e, i, f = _tagged(self, 0)
        start = "start"
        edges = e + [(start, EPSILON, i)] + [(q, EPSILON, start) for q in f]
        return nfa_from_edges(s | {start}, self.input_symbols, edges, start, {start})

    def shuffle(self, other) -> ExtendedNFA:
        """Return an NFA for the shuffle (interleaving) of the two languages.

        Product construction on the ε-free automata: a letter is read either by the
        first component or by the second one.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        a = self.remove_epsilon_transitions()
        b = ensure_extended(other).remove_epsilon_transitions()
        out_a: Dict[State, list] = {q: [] for q in a.states}
        out_b: Dict[State, list] = {q: [] for q in b.states}
        for p, x, q in a._symbolic_edges():
            out_a[p].append((x, q))
        for p, x, q in b._symbolic_edges():
            out_b[p].append((x, q))
        states = {(p, q) for p in a.states for q in b.states}
        table: Dict[Tuple, Dict[Symbol, Set]] = {s: {} for s in states}
        for (p, q) in states:
            for x, p2 in out_a[p]:
                table[(p, q)].setdefault(x, set()).add((p2, q))
            for y, q2 in out_b[q]:
                table[(p, q)].setdefault(y, set()).add((p, q2))
        finals = {(p, q) for p in a._finals() for q in b._finals()}
        return make_nfa(states, set(a.input_symbols) | set(b.input_symbols), table,
                        (a._initial(), b._initial()), finals)
