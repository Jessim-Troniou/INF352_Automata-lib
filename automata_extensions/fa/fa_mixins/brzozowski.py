"""Brzozowski's minimisation (item 50)."""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Dict, Set

from ...utils import EPSILON, State, Symbol, make_dfa, state_key

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


def reverse_determinize(fa):
    """Return ``det(rev(fa))`` built directly (no auxiliary initial state).

    The initial subset is the set of final states of ``fa`` (closed under ε); an
    auxiliary state would leak into the subsets and break the minimality argument
    of Brzozowski's theorem.

    Complexity
    ----------
    O(2^|Q| * |Sigma|) in the worst case.
    """
    table: Dict[State, Dict[Symbol, Set[State]]] = {q: {} for q in fa.states}
    for p, a, q in fa._symbolic_edges():
        table[q].setdefault(a, set()).add(p)

    def close(subset) -> frozenset:
        seen, stack = set(subset), list(subset)
        while stack:
            q = stack.pop()
            for nxt in table[q].get(EPSILON, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return frozenset(seen)

    alphabet = sorted(fa.input_symbols, key=state_key)
    start = close(fa._finals())
    seen = {start}
    queue = deque([start])
    transitions = {}
    while queue:
        subset = queue.popleft()
        row = {}
        for a in alphabet:
            step: Set[State] = set()
            for q in subset:
                step |= table[q].get(a, set())
            nxt = close(step)
            row[a] = nxt
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
        transitions[subset] = row
    finals = {s for s in seen if fa._initial() in s}
    return make_dfa(seen, fa.input_symbols, transitions, start, finals)


class BrzozowskiMixin:
    """``brzozowski_minimize``."""

    def brzozowski_minimize(self) -> ExtendedDFA:
        """Return the minimal complete DFA via ``det(rev(det(rev(A))))``.

        Reversing then determinising yields an accessible DFA for the mirror
        language; doing it twice gives the minimal automaton.  Exponential in the
        worst case, but exact.

        Complexity
        ----------
        O(2^|Q|) in the worst case.

        References
        ----------
        J. A. Brzozowski, *Canonical regular expressions and minimal state graphs*, 1963.
        """
        return reverse_determinize(reverse_determinize(self))
