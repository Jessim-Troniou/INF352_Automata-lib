"""Relations between languages: inclusion, equivalence, disjointness, counter-examples.

Items 24, 25 and 38 of the project.  Both automata must use the *same alphabet*
(a frequent mistake, hence an explicit error).  NFAs are determinised first.
"""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Optional

from automata.fa.dfa import DFA

from ...utils import ensure_extended, state_key
from ...utils.common import _Word, _append_symbol, _empty_word

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


def require_same_alphabet(a, b) -> None:
    """Raise ``ValueError`` unless both automata share their alphabet.

    Complexity
    ----------
    O(|Σ|).
    """
    if frozenset(a.input_symbols) != frozenset(b.input_symbols):
        raise ValueError("the two automata must have the same alphabet: %s vs %s"
                         % (sorted(a.input_symbols), sorted(b.input_symbols)))


class RelationsMixin:
    """Language-level predicates."""

    def complement(self, retain_names: bool = False, minify: bool = False) -> ExtendedDFA:
        """Return the DFA of the complement (over the automaton's alphabet).

        For an NFA the automaton is determinised first.

        Complexity
        ----------
        O(2^|Q|) for an NFA (determinisation), O(|Q| · |Σ|) for a DFA.
        """
        return self.to_dfa().complement(retain_names=retain_names, minify=minify)

    def is_universal(self) -> bool:
        """Decide whether the language is Σ*: complement it, then test emptiness.

        Complexity
        ----------
        O(2^|Q|) for an NFA (determinisation), O(|Q|·|Σ|) for a DFA.
        """
        return self.to_dfa().complement().is_empty()

    def is_included_in(self, other) -> bool:
        """Decide ``L(self) ⊆ L(other)``: ``L1 ∩ complement(L2)`` must be empty.

        Complexity
        ----------
        O(|Q1|·|Q2|·|Σ|) for DFAs.
        """
        a, b = self.to_dfa(), ensure_extended(other).to_dfa()
        require_same_alphabet(a, b)
        return DFA.issubset(a, b)

    def is_equivalent(self, other) -> bool:
        """Decide ``L(self) = L(other)`` by double inclusion.

        Complexity
        ----------
        O(|Q1|·|Q2|·|Σ|) for DFAs.
        """
        return self.is_included_in(other) and ensure_extended(other).is_included_in(self)

    def is_disjoint_from(self, other) -> bool:
        """Decide ``L(self) ∩ L(other) = ∅``.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) for DFAs.
        """
        a, b = self.to_dfa(), ensure_extended(other).to_dfa()
        require_same_alphabet(a, b)
        return DFA.isdisjoint(a, b)

    def counterexample(self, other) -> Optional[_Word]:
        """Return a shortest word accepted by exactly one of the two automata.

        Breadth-first search of the synchronous product until the finality of the
        two components differs; ``None`` means the languages are equal.

        Complexity
        ----------
        O(|Q1|·|Q2|·|Σ|).
        """
        a = self.to_dfa().complete()
        b = ensure_extended(other).to_dfa().complete()
        require_same_alphabet(a, b)
        alphabet = sorted(a.input_symbols, key=state_key)
        start = (a.initial_state, b.initial_state)
        seen = {start}
        queue = deque([(start, _empty_word(alphabet))])
        while queue:
            (p, q), word = queue.popleft()
            if (p in a.final_states) != (q in b.final_states):
                return word
            for x in alphabet:
                nxt = (a.transitions[p][x], b.transitions[q][x])
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, _append_symbol(word, x)))
        return None
