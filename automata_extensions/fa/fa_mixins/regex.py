"""Automaton → regular expression by state elimination (item 53)."""
from __future__ import annotations

from typing import Iterable, List, Optional

from ...regex.ast import Regex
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

        The states are removed in ``order`` (default: sorted order).  The result
        depends on the order but always denotes the same language.

        Complexity
        ----------
        O(|Q|^3) regex operations; the expression itself can grow exponentially.

        References
        ----------
        Hopcroft, Motwani & Ullman, section 3.2.2.
        """
        return self.elimination_steps(order)[-1].regex()
