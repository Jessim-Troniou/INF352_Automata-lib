"""Normalised generalised automaton and the state-elimination method (items 39, 53).

A *normalised* ε-NFA has one initial state without incoming edge and one final
state without outgoing edge.  Its edges are labelled by regular expressions
(that is a GNFA).  Eliminating an internal state ``q`` replaces every path
``p -r1-> q -r2*-> q -r3-> s`` by a direct edge ``p -r1·r2*·r3-> s``; when only
the initial and the final state are left, the label between them is the regex.
"""
from __future__ import annotations

from typing import Dict, FrozenSet, Iterable, List, Optional, Tuple

from ..regex.ast import EMPTY, EPS, Regex, Symbol, concat, star, union
from ..utils import EPSILON, State, fresh_state, sorted_states, state_label


class GeneralizedAutomaton:
    """Immutable automaton whose edges carry regular expressions."""

    def __init__(self, states: Iterable[State], initial: State, final: State,
                 labels: Dict[Tuple[State, State], Regex]) -> None:
        """Store the states, endpoints and regular-expression labels."""
        self.states: FrozenSet[State] = frozenset(states)
        self.initial = initial
        self.final = final
        self.labels: Dict[Tuple[State, State], Regex] = dict(labels)

    @classmethod
    def from_fa(cls, fa) -> "GeneralizedAutomaton":
        """Normalise ``fa``: fresh initial and final states joined by ε-edges.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        taken = set(fa.states)
        start = fresh_state(taken, "start")
        taken.add(start)
        end = fresh_state(taken, "end")
        labels: Dict[Tuple[State, State], Regex] = {}

        def add(p: State, q: State, r: Regex) -> None:
            labels[(p, q)] = union(labels.get((p, q), EMPTY), r)

        add(start, fa._initial(), EPS)
        for p, a, q in fa._symbolic_edges():
            add(p, q, EPS if a == EPSILON else Symbol(a))
        for f in fa._finals():
            add(f, end, EPS)
        return cls(set(fa.states) | {start, end}, start, end, labels)

    def internal_states(self) -> List[State]:
        """Return the states that can still be eliminated, in sorted order.

        Complexity
        ----------
        O(|Q| log |Q|).
        """
        return [q for q in sorted_states(self.states) if q not in (self.initial, self.final)]

    def eliminate(self, state: State) -> "GeneralizedAutomaton":
        """Return the automaton without ``state`` (new object).

        Complexity
        ----------
        O(|Q|^2) regex operations.
        """
        if state in (self.initial, self.final) or state not in self.states:
            raise ValueError("%r cannot be eliminated" % (state,))
        loop = star(self.labels.get((state, state), EMPTY))
        incoming = [(p, r) for (p, q), r in self.labels.items() if q == state and p != state]
        outgoing = [(s, r) for (p, s), r in self.labels.items() if p == state and s != state]
        new = {k: r for k, r in self.labels.items() if state not in k}
        for p, r_in in incoming:
            for s, r_out in outgoing:
                new[(p, s)] = union(new.get((p, s), EMPTY), concat(r_in, loop, r_out))
        return GeneralizedAutomaton(self.states - {state}, self.initial, self.final, new)

    def regex(self) -> Regex:
        """Return the label between the initial and final states (all others eliminated).

        Complexity
        ----------
        O(|Q|).
        """
        if self.internal_states():
            raise ValueError("internal states remain: eliminate them first")
        return self.labels.get((self.initial, self.final), EMPTY)

    def eliminate_all(self, order: Optional[Iterable[State]] = None) -> "GeneralizedAutomaton":
        """Eliminate every internal state following ``order`` (default: sorted).

        Complexity
        ----------
        O(|Q|^3) regex operations.
        """
        current = self
        for q in (list(order) if order is not None else self.internal_states()):
            current = current.eliminate(q)
        return current

    def __str__(self) -> str:
        """Display the labelled edges of the generalised automaton."""
        lines = ["%s -[%s]-> %s" % (state_label(p), r, state_label(q))
                 for (p, q), r in sorted(self.labels.items(),
                                         key=lambda kv: (str(kv[0][0]), str(kv[0][1])))]
        return "\n".join(lines)
