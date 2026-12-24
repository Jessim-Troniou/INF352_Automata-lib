"""Synchronous product and the operations built on it (items 23, 42, 43, 44)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from automata.fa.dfa import DFA

from ...utils import ensure_extended, make_dfa
from ..fa_mixins.relations import require_same_alphabet

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class ProductMixin:
    """``product``, ``union``, ``intersection``, ``difference`` on DFAs."""

    def product(
        self, other, is_final: Callable[[bool, bool], bool] = lambda a, b: a and b,
    ) -> ExtendedDFA:
        """Return the product DFA, built lazily: only the reachable pairs are created.

        ``is_final(p_is_final, q_is_final)`` decides which pairs are final
        (``and`` = intersection, ``or`` = union, ``a and not b`` = difference).

        Raises
        ------
        ValueError
            If the alphabets differ.

        Complexity
        ----------
        O(|Q1|·|Q2|·|Σ|).
        """
        a, b = self._operands(other)
        # Reuse the native reachable-pair graph. Only the acceptance rule is custom.
        graph = DFA.intersection(a, b, retain_names=True, minify=False)
        finals = {(p, q) for p, q in graph.states
                  if is_final(p in a.final_states, q in b.final_states)}
        return make_dfa(graph.states, graph.input_symbols, graph.transitions,
                        graph.initial_state, finals)

    def _operands(self, other):
        """Check the alphabet and keep both components total, including their sinks."""
        right = ensure_extended(other).to_dfa()
        require_same_alphabet(self, right)
        return self.complete(), right.complete()

    def _combine(self, other, operation, retain_names: bool, minify: bool):
        """Preserve pair labels before applying the extension's naming convention."""
        left, right = self._operands(other)
        result = operation(left, right, retain_names=True, minify=False)
        return result.minimize(keep_original_names=retain_names) if minify else result

    def intersection(self, other, *,
                     retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∩ L2``: product whose final pairs are final on both sides.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self._combine(other, DFA.intersection, retain_names, minify)

    def union(self, other, *, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∪ L2``: product whose final pairs are final on one side.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self._combine(other, DFA.union, retain_names, minify)

    def difference(self, other, *, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∖ L2`` = ``L1 ∩ complement(L2)``.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self._combine(other, DFA.difference, retain_names, minify)
