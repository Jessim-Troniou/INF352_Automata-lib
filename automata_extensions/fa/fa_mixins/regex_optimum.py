"""Searching a short regular expression among several elimination orders."""
from __future__ import annotations

import itertools
import math
import random
from typing import List, Tuple

from ...regex.ast import Regex
from ...utils import State, sorted_states


def _orders(states: List[State], degree, max_orders: int) -> List[Tuple[State, ...]]:
    """All permutations if they are few enough, otherwise a set of heuristic orders."""
    if math.factorial(len(states)) <= max_orders:
        return list(itertools.permutations(states))
    base = sorted_states(states)
    by_degree = sorted(base, key=lambda q: (degree[q], str(q)))
    orders = [tuple(base), tuple(reversed(base)), tuple(by_degree), tuple(reversed(by_degree))]
    rng = random.Random(0)
    while len(orders) < max_orders:
        shuffled = base[:]
        rng.shuffle(shuffled)
        orders.append(tuple(shuffled))
    return orders


def _score(regex: Regex):
    """Rank expressions by tree size, printed length and lexical order."""
    return (regex.size(), len(str(regex)), str(regex))


class RegexOptimumMixin:
    """Best expression over many orders (a heuristic: no global optimality guarantee)."""

    def _degrees(self):
        """Sum the numbers of distinct incoming and outgoing neighbours."""
        out, inc = self._adjacency(), self._reverse_adjacency()
        return {q: len(out[q]) + len(inc[q]) for q in self.states}

    def to_regex_optimum(self, max_orders: int = 720) -> Regex:
        """Return the smallest regex found by state elimination over several orders.

        Every permutation is tried when there are at most ``max_orders`` of them,
        otherwise a few heuristic orders (sorted, by degree, random shuffles).

        Complexity
        ----------
        O(max_orders · |Q|^3).
        """
        orders = _orders(sorted_states(self.states), self._degrees(), max_orders)
        candidates = itertools.chain([self.to_regex()], (self.to_regex(o) for o in orders))
        return min(candidates, key=_score)

    def to_regex_arden_optimum(self, max_orders: int = 720) -> Regex:
        """Same search with Arden's method (orders of the non-initial states).

        Complexity
        ----------
        O(max_orders · |Q|^3).
        """
        others = [q for q in sorted_states(self.states) if q != self._initial()]
        orders = _orders(others, self._degrees(), max_orders)
        return min((self.to_regex_arden(o) for o in orders), key=_score)
