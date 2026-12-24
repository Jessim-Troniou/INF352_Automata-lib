"""Systems of rational (right-linear) language equations and Arden's lemma.

A finite automaton ``A`` defines the system ``X_q = Σ_(q -a-> p) a·X_p ∪ [q final]·ε``
whose *least* solution gives ``X_q = L_q`` = the language accepted from ``q``.
It is solved by Gaussian elimination, each step using

    **Arden's lemma**: the equation ``X = A·X ∪ B`` has the solution ``X = A*·B``
    (the unique one when ``ε ∉ A``, the least one in general).

Project items 57 (Arden) and 58 (systems of equations).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterable, List, Optional, Tuple

from .regex.ast import EMPTY, EPS, Regex, Symbol, _wrap, concat, star, union
from .utils import EPSILON, sorted_states, state_label


def arden(a: Regex, b: Regex) -> Regex:
    """Solve ``X = a·X ∪ b`` and return ``a*·b``.

    Complexity
    ----------
    O(|a| + |b|) to build the result.
    """
    return concat(star(a), b)


@dataclass(frozen=True)
class ArdenSolution:
    """Result of :meth:`EquationSystem.solve`: the regex and the readable steps."""

    regex: Regex
    steps: Tuple[str, ...]


class EquationSystem:
    """The system of equations attached to a finite automaton."""

    def __init__(self, variables: Iterable, initial, coefficients: Dict, constants: Dict) -> None:
        """Copy the equations and use the empty language for missing constants."""
        self.variables: FrozenSet = frozenset(variables)
        self.initial = initial
        self._coeff = {v: dict(coefficients.get(v, {})) for v in self.variables}
        self._const = {v: constants.get(v, EMPTY) for v in self.variables}

    @classmethod
    def from_fa(cls, fa) -> "EquationSystem":
        """Build the system of ``fa`` (one equation per state).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        coeff: Dict = {q: {} for q in fa.states}
        for p, label, q in fa._symbolic_edges():
            term = EPS if label == EPSILON else Symbol(label)
            coeff[p][q] = union(coeff[p].get(q, EMPTY), term)
        finals = fa._finals()
        const = {q: (EPS if q in finals else EMPTY) for q in fa.states}
        return cls(fa.states, fa._initial(), coeff, const)

    # --------------------------------------------------------------- display
    def equation(self, variable) -> str:
        """Return the text of one equation, e.g. ``X_0 = bX_0 | aX_1 | ()``.

        Complexity
        ----------
        O(size of the equation).
        """
        return self._format(variable, self._coeff, self._const)

    def __str__(self) -> str:
        """Render one equation per line in a stable variable order."""
        return "\n".join(self.equation(v) for v in sorted_states(self.variables))

    @staticmethod
    def _format(variable, coeff, const) -> str:
        """Write one equation using its coefficients and constant term."""
        terms: List[str] = []
        for p in sorted_states(coeff[variable]):
            r = coeff[variable][p]
            prefix = "" if r == EPS else _wrap(r, 2)
            terms.append("%sX_%s" % (prefix, state_label(p)))
        if const[variable] != EMPTY:
            terms.append(str(const[variable]))
        return "X_%s = %s" % (state_label(variable), " | ".join(terms) if terms else "∅")

    # ---------------------------------------------------------------- solving
    def solve(self, order: Optional[Iterable] = None) -> ArdenSolution:
        """Solve the system for the initial state by Gaussian elimination + Arden.

        Parameters
        ----------
        order : iterable, optional
            Order in which the *other* variables are eliminated (default: sorted).
            The variable of the initial state is always solved last.

        Complexity
        ----------
        O(|Q|^3) regex operations (each elimination touches at most |Q|^2 terms).
        """
        others = [v for v in sorted_states(self.variables) if v != self.initial]
        if order is not None:
            chosen = [v for v in order if v != self.initial]
            if sorted_states(chosen) != others:
                raise ValueError("order must be a permutation of the variables")
            others = chosen
        coeff = {v: dict(c) for v, c in self._coeff.items()}
        const = dict(self._const)
        remaining = set(self.variables)
        steps: List[str] = ["Initial system:"]
        steps.extend("  " + self._format(v, coeff, const) for v in sorted_states(self.variables))
        for q in others + [self.initial]:
            loop = coeff[q].pop(q, EMPTY)
            head = star(loop) if loop != EMPTY else EPS
            if loop != EMPTY:
                steps.append("Arden on X_%s with A = %s: X_%s = (%s)*·(rest)"
                             % (state_label(q), loop, state_label(q), loop))
            for p in list(coeff[q]):
                coeff[q][p] = concat(head, coeff[q][p])
            const[q] = concat(head, const[q])
            remaining.discard(q)
            for x in remaining:
                if q in coeff[x]:
                    factor = coeff[x].pop(q)
                    for p, r in coeff[q].items():
                        coeff[x][p] = union(coeff[x].get(p, EMPTY), concat(factor, r))
                    const[x] = union(const[x], concat(factor, const[q]))
            steps.append("  " + self._format(q, coeff, const) + "   (substituted elsewhere)")
        return ArdenSolution(const[self.initial], tuple(steps))
