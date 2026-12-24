"""Reading a word: recognition, traces and runs (items 15 and 16)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple, Union

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from ...utils import (EPSILON, State, Symbol, state_label, to_symbols)

Word = Union[str, Sequence[Symbol]]


@dataclass(frozen=True)
class Run:
    """Outcome of reading a word.

    ``configurations[i]`` is the set of active states after ``i`` letters
    (epsilon-closed); for a DFA every configuration has at most one state.
    """

    word: Tuple[Symbol, ...]
    configurations: Tuple[FrozenSet[State], ...]
    accepted: bool
    error: Optional[str] = None

    def path(self) -> str:
        """Readable trace such as ``q0 → q1 → q2 → accept``.

        Complexity
        ----------
        O(|word|).
        """
        def show(conf: FrozenSet[State]) -> str:
            if len(conf) == 1:
                return state_label(next(iter(conf)))
            return state_label(frozenset(conf)) if conf else "∅"

        text = " → ".join(show(c) for c in self.configurations)
        if self.error:
            return text + " → reject (%s)" % self.error
        return text + (" → accept" if self.accepted else " → reject")

    def __str__(self) -> str:
        """Display the path and its acceptance verdict."""
        return self.path()


class WordMixin:
    """Simulation of the automaton on a word."""

    def _transition_table(self) -> Dict[State, Dict[Symbol, FrozenSet[State]]]:
        """Index immutable target sets by source state and input symbol."""
        table: Dict[State, Dict[Symbol, set]] = {q: {} for q in self.states}
        for p, a, q in self._symbolic_edges():
            table[p].setdefault(a, set()).add(q)
        return {q: {a: frozenset(t) for a, t in row.items()} for q, row in table.items()}

    @staticmethod
    def _close(subset, table) -> FrozenSet[State]:
        """Follow zero or more epsilon edges from the supplied states."""
        seen = set(subset)
        stack = list(seen)
        while stack:
            q = stack.pop()
            for nxt in table[q].get(EPSILON, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return frozenset(seen)

    def states_trace(self, word: Word) -> List[FrozenSet[State]]:
        """Return the successive sets of active states (initial configuration first).

        For an NFA each set is closed under ε-transitions; for a DFA it is a
        singleton (or empty once a transition is missing).

        Raises
        ------
        ValueError
            If the word contains a letter outside the alphabet.

        Complexity
        ----------
        O(|word| · (|Q| + |E|)).
        """
        table = self._transition_table()
        current = self._close([self._initial()], table)
        trace = [current]
        for a in to_symbols(word):
            if a not in self.input_symbols:
                raise ValueError("symbol %r is not in the alphabet" % (a,))
            step = set()
            for q in current:
                step |= table[q].get(a, frozenset())
            current = self._close(step, table)
            trace.append(current)
        return trace

    def accepts(self, word: Word) -> bool:
        """Return ``True`` iff the word is accepted (a letter outside Σ means rejected).

        Complexity
        ----------
        O(|word| · (|Q| + |E|)).
        """
        if isinstance(word, str) and isinstance(self, (DFA, NFA)):
            return self.accepts_input(word)
        try:
            return bool(self.states_trace(word)[-1] & self._finals())
        except ValueError:
            return False

    def run(self, word: Word) -> Run:
        """Read ``word`` and return a :class:`Run` (never raises on a bad letter).

        Complexity
        ----------
        O(|word| · (|Q| + |E|)).
        """
        symbols = to_symbols(word)
        table = self._transition_table()
        current = self._close([self._initial()], table)
        configs = [current]
        error = None
        for a in symbols:
            if a not in self.input_symbols:
                error = "symbol %r is not in the alphabet" % (a,)
                break
            step = set()
            for q in current:
                step |= table[q].get(a, frozenset())
            current = self._close(step, table)
            configs.append(current)
        accepted = error is None and bool(configs[-1] & self._finals())
        return Run(symbols, tuple(configs), accepted, error)

    def execution_trace(self, word: Word) -> list[tuple[State, Symbol, State]]:
        """Return the list of steps ``(source, letter, target)`` of the reading.

        For a deterministic automaton the ends are plain states and the list stops
        early if a transition is missing; otherwise they are frozensets of states.

        Complexity
        ----------
        O(|word| · (|Q| + |E|)).
        """
        symbols = to_symbols(word)
        configs = self.states_trace(symbols)
        deterministic = self.is_deterministic()
        steps = []
        for i, a in enumerate(symbols):
            src, dst = configs[i], configs[i + 1]
            if deterministic:
                if not dst:
                    break
                steps.append((next(iter(src)), a, next(iter(dst))))
            else:
                steps.append((src, a, dst))
        return steps
