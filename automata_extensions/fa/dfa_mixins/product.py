"""Synchronous product and the operations built on it (items 23, 42, 43, 44)."""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Callable

from ...utils import ensure_extended, make_dfa, state_key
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
        other = ensure_extended(other).to_dfa()
        require_same_alphabet(self, other)
        a, b = self.complete(), other.complete()
        alphabet = sorted(a.input_symbols, key=state_key)
        start = (a.initial_state, b.initial_state)
        table = {}
        queue = deque([start])
        seen = {start}
        while queue:
            p, q = queue.popleft()
            row = {}
            for x in alphabet:
                nxt = (a.transitions[p][x], b.transitions[q][x])
                row[x] = nxt
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
            table[(p, q)] = row
        finals = {(p, q) for (p, q) in seen
                  if is_final(p in a.final_states, q in b.final_states)}
        return make_dfa(seen, a.input_symbols, table, start, finals)

    def _finish(self, result, retain_names: bool, minify: bool):
        """Apply optional minimisation to the product automaton."""
        return result.minimize(keep_original_names=retain_names) if minify else result

    def intersection(self, other, *,
                     retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∩ L2``: product whose final pairs are final on both sides.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self._finish(self.product(other, lambda x, y: x and y), retain_names, minify)

    def union(self, other, *, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∪ L2``: product whose final pairs are final on one side.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self._finish(self.product(other, lambda x, y: x or y), retain_names, minify)

    def difference(self, other, *, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of ``L1 ∖ L2`` = ``L1 ∩ complement(L2)``.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        second = ensure_extended(other).to_dfa()
        require_same_alphabet(self, second)
        return self._finish(self.intersection(second.complement()), retain_names, minify)
