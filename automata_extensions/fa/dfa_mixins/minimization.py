"""Distinguishable states, Myhill–Nerode classes and minimisation (items 29-32).

The *table-filling* algorithm marks the pair {p, q} at round 0 if exactly one of
them is final, and at round r if some letter leads to a pair marked at an earlier
round.  The round of a pair is the length of a shortest word that separates the
two states.
"""
from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, Dict, FrozenSet, List, Optional

from ...utils import State, make_dfa, sorted_states, state_key

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class MinimizationMixin:
    """Pair table, classes, ``minimize`` and ``is_minimal``."""

    def _marking(self):
        """Mark distinguishable pairs by shortest separating suffix length."""
        d = self.complete()
        states = sorted_states(d.states)
        alphabet = sorted(d.input_symbols, key=state_key)
        pairs = [frozenset(p) for p in combinations(states, 2)]
        marks: Dict[FrozenSet[State], int] = {}
        for pair in pairs:
            p, q = tuple(pair)
            if (p in d.final_states) != (q in d.final_states):
                marks[pair] = 0
        rnd = 0
        while True:
            rnd += 1
            fresh = {}
            for pair in pairs:
                if pair in marks:
                    continue
                p, q = sorted_states(pair)
                for a in alphabet:
                    image = frozenset((d.transitions[p][a], d.transitions[q][a]))
                    if len(image) == 2 and image in marks:
                        fresh[pair] = rnd
                        break
            if not fresh:
                break
            marks.update(fresh)
        return d, states, pairs, marks

    def pair_table(self) -> Dict[FrozenSet[State], Optional[int]]:
        """Return ``{pair: round}`` (``None`` = not distinguishable) for every pair of states.

        The automaton is completed first (a missing transition goes to a sink).

        Complexity
        ----------
        O(|Q|^3 · |Σ|): |Q|^2 pairs are scanned at each round and there are at most |Q| rounds
        (a shortest distinguishing word is shorter than |Q|).
        """
        _d, _states, pairs, marks = self._marking()
        return {pair: marks.get(pair) for pair in pairs}

    def distinguishable_states(self) -> FrozenSet[FrozenSet[State]]:
        """Return the set of distinguishable pairs ``{p, q}``.

        Complexity
        ----------
        O(|Q|^3 · |Σ|) (|Q|^2 pairs per round, at most |Q| rounds).
        """
        _d, _states, _pairs, marks = self._marking()
        return frozenset(marks)

    def pair_table_str(self, show_round: bool = False) -> str:
        """Return the triangular table as text (``x`` or the round number = marked).

        Complexity
        ----------
        O(|Q|^3 · |Σ|) for the table, then O(|Q|^2) to print it.
        """
        _d, states, _pairs, marks = self._marking()
        labels = [str(s) for s in states]
        width = max(len(s) for s in labels)
        lines = [" " * width + " " + " ".join(label.ljust(width) for label in labels[:-1])]
        for i in range(1, len(states)):
            cells = []
            for j in range(i):
                mark = marks.get(frozenset((states[i], states[j])))
                text = "-" if mark is None else (str(mark) if show_round else "x")
                cells.append(text.ljust(width))
            lines.append(labels[i].rjust(width) + " " + " ".join(cells))
        return "\n".join(line.rstrip() for line in lines)

    def print_pair_table(self, show_round: bool = False) -> None:
        """Print :meth:`pair_table_str`.

        Complexity
        ----------
        O(|Q|^3 · |Σ|).
        """
        print(self.pair_table_str(show_round))

    def distinguishing_word(self, p: State, q: State) -> Optional[str]:
        """Return a shortest word separating the states ``p`` and ``q`` (``None`` if equivalent).

        Complexity
        ----------
        O(|Q|^3 · |Σ|) for the table, then O(|Q| · |Σ|) for the word.
        """
        d, _states, _pairs, marks = self._marking()
        pair = frozenset((p, q))
        if p == q or pair not in marks:
            return None
        alphabet = sorted(d.input_symbols, key=state_key)
        word = ""
        while marks[pair] > 0:
            r = marks[pair]
            p, q = sorted_states(pair)
            for a in alphabet:
                image = frozenset((d.transitions[p][a], d.transitions[q][a]))
                if len(image) == 2 and marks.get(image, r) < r:
                    word += a
                    pair = image
                    break
        return word

    def equivalence_classes(self) -> List[FrozenSet[State]]:
        """Return the Myhill–Nerode classes: sets of pairwise non-distinguishable states.

        Complexity
        ----------
        Same as :meth:`pair_table`.
        """
        _d, states, _pairs, marks = self._marking()
        classes: List[FrozenSet[State]] = []
        done = set()
        for s in states:
            if s in done:
                continue
            members = {s} | {t for t in states if t != s and frozenset((s, t)) not in marks}
            done |= members
            classes.append(frozenset(members))
        return classes

    def is_minimal(self) -> bool:
        """Return ``True`` iff the DFA is complete, accessible and has singleton classes.

        Complexity
        ----------
        O(|Q|^3 · |Σ|).
        """
        return (self.is_complete() and self.accessible_states() == frozenset(self.states)
                and all(len(c) == 1 for c in self.equivalence_classes()))

    def minimize(self, keep_original_names: bool = False) -> ExtendedDFA:
        """Return the minimal complete DFA: drop unreachable states, merge equivalent ones.

        States of the result are the classes (frozensets) unless
        ``keep_original_names=True``, in which case each class is named by its
        smallest member.

        Complexity
        ----------
        Same as :meth:`pair_table`.

        References
        ----------
        Hopcroft, Motwani & Ullman, section 4.4.
        """
        d = self.complete()
        d = d.induced_subautomaton(d.accessible_states())
        classes = d.equivalence_classes()
        owner = {q: c for c in classes for q in c}

        def name(cls: FrozenSet[State]):
            return sorted_states(cls)[0] if keep_original_names else cls

        table: Dict = {}
        for cls in classes:
            rep = sorted_states(cls)[0]
            table[name(cls)] = {a: name(owner[t]) for a, t in d.transitions[rep].items()}
        finals = {name(c) for c in classes if next(iter(c)) in d.final_states}
        return make_dfa(table.keys(), d.input_symbols, table, name(owner[d.initial_state]), finals)
