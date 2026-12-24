"""Automaton morphisms, projections and quotients (item 61), plus renaming."""
from __future__ import annotations

from typing import TYPE_CHECKING, Mapping, Optional

from ...utils import (EPSILON, State, Symbol, nfa_from_edges, sorted_states)

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA
    from ..nfa import ExtendedNFA


class MorphismMixin:
    """State maps and letter maps."""

    def is_morphism_to(self, other, state_map: Mapping[State, State], strict: bool = False) -> bool:
        """Check that ``state_map`` is a morphism ``self -> other``.

        It must map the initial state to the initial state, send every edge
        ``p -a-> q`` to an edge ``h(p) -a-> h(q)`` and every final state to a final
        state (``strict=True`` asks for ``p`` final ⇔ ``h(p)`` final).

        Complexity
        ----------
        O(|E|).
        """
        from ...utils import ensure_extended

        other = ensure_extended(other)
        if set(state_map) != set(self.states) or not set(state_map.values()) <= set(other.states):
            return False
        if state_map[self._initial()] != other._initial():
            return False
        targets = set(other._symbolic_edges())
        if any((state_map[p], a, state_map[q]) not in targets
               for p, a, q in self._symbolic_edges()):
            return False
        for q in self.states:
            if q in self._finals() and state_map[q] not in other._finals():
                return False
            if strict and q not in self._finals() and state_map[q] in other._finals():
                return False
        return True

    def quotient_by(self, state_map: Mapping[State, State]) -> ExtendedNFA:
        """Merge states following ``state_map`` and return the resulting NFA.

        The merge need not be a congruence (that is why the result is an NFA).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if set(state_map) != set(self.states):
            raise ValueError("state_map must be defined on every state")
        edges = [(state_map[p], a, state_map[q]) for p, a, q in self._symbolic_edges()]
        return nfa_from_edges(set(state_map.values()), self.input_symbols, edges,
                              state_map[self._initial()], {state_map[f] for f in self._finals()})

    def project(self, symbol_map: Mapping[Symbol, Optional[Symbol]]) -> ExtendedNFA:
        """Relabel the letters with ``symbol_map`` (``None`` erases a letter) → NFA.

        Letters absent from the map are kept.  Erased letters become ε-edges.

        Complexity
        ----------
        O(|E|).
        """
        def image(a: Symbol) -> Symbol:
            if a == EPSILON:
                return EPSILON
            new = symbol_map.get(a, a)
            return EPSILON if new is None else new

        edges = [(p, image(a), q) for p, a, q in self._symbolic_edges()]
        alphabet = {image(a) for a in self.input_symbols} - {EPSILON}
        return nfa_from_edges(self.states, alphabet, edges, self._initial(), self._finals())

    def relabel(self, mapping: Mapping[State, State]) -> ExtendedDFA | ExtendedNFA:
        """Rename the states with an injective ``mapping`` (same family as ``self``).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if set(mapping) != set(self.states) or len(set(mapping.values())) != len(mapping):
            raise ValueError("mapping must be a bijection on the states")
        edges = [(mapping[p], a, mapping[q]) for p, a, q in self._symbolic_edges()]
        return self._build_like(set(mapping.values()), edges, mapping[self._initial()],
                                {mapping[f] for f in self._finals()})

    def renamed(self, prefix: str = "q") -> ExtendedDFA | ExtendedNFA:
        """Return an isomorphic automaton whose states are ``q0, q1, ...`` in BFS order.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        order = self.bfs()
        order.extend(sorted_states(self.states.difference(order)))
        return self.relabel({q: "%s%d" % (prefix, i) for i, q in enumerate(order)})
