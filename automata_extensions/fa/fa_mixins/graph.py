"""Graph view of a finite automaton: the hooks every generic algorithm relies on.

Each concrete class (DFA / NFA / GNFA) provides three tiny hooks:

* ``_edges()``  -> list of ``(source, label, target)`` (label ``''`` = epsilon);
* ``_initial()`` -> the initial state;
* ``_finals()``  -> frozenset of final states.

Everything else (BFS, accessible states, SCC, ...) is written *once*, at the FA
level, on top of these hooks, so it works for DFA, NFA and GNFA alike.
"""
from __future__ import annotations

from typing import Dict, FrozenSet, Iterable, List, Set, Tuple

from ...utils import State, Symbol, make_dfa, make_nfa, sorted_states

Edge = Tuple[State, Symbol, State]


class GraphMixin:
    """Hooks, adjacency lists and direct neighbourhood."""

    # ---- hooks (overridden by ExtendedDFA / ExtendedNFA / ExtendedGNFA) ----
    def _edges(self) -> List[Edge]:
        """Return triples containing the source, label and target of each edge."""
        raise NotImplementedError

    def _initial(self) -> State:
        """Return the state at which a run starts."""
        return self.initial_state

    def _finals(self) -> FrozenSet[State]:
        """Return an immutable set of accepting states."""
        return frozenset(self.final_states)

    def _symbolic_edges(self) -> List[Edge]:
        """Edges whose label is a letter or epsilon (not available for a GNFA)."""
        return self._edges()

    def _is_dfa_class(self) -> bool:
        """Indicate whether each transition has a single deterministic target."""
        return False

    # ---- helpers -----------------------------------------------------------
    def _check_state(self, state: State) -> None:
        """Raise ValueError if the state does not belong to this automaton."""
        if state not in self.states:
            raise ValueError("unknown state: %r" % (state,))

    def _adjacency(self) -> Dict[State, Tuple[State, ...]]:
        """Successor lists (duplicates removed, sorted); every state is a key.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|) including state and edge ordering.
        """
        succ: Dict[State, Set[State]] = {q: set() for q in self.states}
        for p, _label, q in self._edges():
            succ[p].add(q)
        return {q: tuple(sorted_states(s)) for q, s in succ.items()}

    def _reverse_adjacency(self) -> Dict[State, Tuple[State, ...]]:
        """List the distinct predecessors of every state in a stable order."""
        pred: Dict[State, Set[State]] = {q: set() for q in self.states}
        for p, _label, q in self._edges():
            pred[q].add(p)
        return {q: tuple(sorted_states(s)) for q, s in pred.items()}

    def _build_like(self, states: Iterable[State], edges: Iterable[Edge], initial: State,
                    finals: Iterable[State], alphabet: Iterable[Symbol] = None):
        """Build an automaton of the same family (DFA stays DFA, NFA stays NFA)."""
        alphabet = self.input_symbols if alphabet is None else alphabet
        states = list(states)
        if self._is_dfa_class():
            table: Dict[State, Dict[Symbol, State]] = {q: {} for q in states}
            for p, a, q in edges:
                table[p][a] = q
            return make_dfa(states, alphabet, table, initial, finals)
        nfa_table: Dict[State, Dict[Symbol, Set[State]]] = {q: {} for q in states}
        for p, a, q in edges:
            nfa_table[p].setdefault(a, set()).add(q)
        return make_nfa(states, alphabet, nfa_table, initial, finals)

    # ---- public API ----------------------------------------------------------
    def successors_graph(self, state: State) -> FrozenSet[State]:
        """Return the direct successors of ``state`` (whatever the letter).

        Named ``*_graph`` so it does not clash with ``DFA.successors`` of
        automata-lib, which manipulates *words*.

        Complexity
        ----------
        O(|E|).
        """
        self._check_state(state)
        return frozenset(self._adjacency()[state])

    def predecessors_graph(self, state: State) -> FrozenSet[State]:
        """Return the direct predecessors of ``state`` (reverse traversal of the edges).

        Complexity
        ----------
        O(|E|).
        """
        self._check_state(state)
        return frozenset(self._reverse_adjacency()[state])
