"""Automaton → regular expression by state elimination (item 53)."""
from __future__ import annotations

from typing import Iterable, List, Optional

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA

from ...regex.ast import EMPTY, Regex
from ...regex.parser import parse_regex
from ...utils import State, sorted_states
from ..generalized import GeneralizedAutomaton


def check_order(states, order: Iterable[State]) -> List[State]:
    """Return ``order`` as a list after checking it is a permutation of ``states``.

    Complexity
    ----------
    O(|Q| log |Q|).
    """
    order = list(order)
    if sorted_states(order) != sorted_states(states):
        raise ValueError("order must be a permutation of the states")
    return order


class RegexMixin:
    """``to_regex`` (state elimination)."""

    def to_generalized(self) -> GeneralizedAutomaton:
        """Return the normalised generalised automaton (fresh start / end states).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return GeneralizedAutomaton.from_fa(self)

    def elimination_steps(self, order: Optional[Iterable[State]] = None
                          ) -> List[GeneralizedAutomaton]:
        """Return the generalised automata obtained after each elimination (first = initial).

        Complexity
        ----------
        O(|Q|^3) regex operations.
        """
        order = check_order(self.states, order if order is not None else sorted_states(self.states))
        current = self.to_generalized()
        steps = [current]
        for q in order:
            current = current.eliminate(q)
            steps.append(current)
        return steps

    def to_regex(self, order: Optional[Iterable[State]] = None) -> Regex:
        """Return a :class:`Regex` for the language, by elimination of the states.

        By default the native GNFA chooses the order for alphanumeric alphabets.
        An explicit order or literal metacharacters use the extension’s AST.

        Complexity
        ----------
        O(|Q|^3) regex operations; the expression itself can grow exponentially.

        References
        ----------
        Hopcroft, Motwani & Ullman, section 3.2.2.
        """
        # GNFA treats labels as regex text. Punctuation such as "." or "*"
        # must remain literal in our AST, so only pass ordinary letters here.
        if order is not None or not all(len(a) == 1 and a.isalnum() for a in self.input_symbols):
            return self.elimination_steps(order)[-1].regex()
        if isinstance(self, DFA):
            gnfa = GNFA.from_dfa(self)
        else:
            # Remove epsilon first: a native GNFA may otherwise produce a
            # standalone "?" for a loop labelled only with the empty word.
            gnfa = GNFA.from_nfa(self.eliminate_lambda())
        text = gnfa.to_regex()
        return EMPTY if text is None else parse_regex(text)
