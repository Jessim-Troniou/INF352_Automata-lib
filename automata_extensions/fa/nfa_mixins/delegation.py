"""DFA-level services made available on an NFA through determinisation."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA
    from ..dfa_mixins.syntactic_monoid import SyntacticMonoid
    from ...utils import State
    from ...utils.common import _Word


class DeterminizedServicesMixin:
    """Each method determinises first, then calls the DFA implementation."""

    def minimize(self, keep_original_names: bool = False) -> ExtendedDFA:
        """Minimal complete DFA of the language (determinise, then minimise).

        Complexity
        ----------
        Determinisation, then native refinement on the complete DFA.
        """
        return self.to_dfa().minimize(keep_original_names=keep_original_names)

    def syntactic_monoid(self) -> SyntacticMonoid:
        """Syntactic monoid of the language.

        Complexity
        ----------
        Determinisation, then the DFA cost.
        """
        return self.to_dfa().syntactic_monoid()

    def residual_automaton(self) -> ExtendedDFA:
        """Residual automaton of the language.

        Complexity
        ----------
        Determinisation, then the DFA cost.
        """
        return self.to_dfa().residual_automaton()

    def residual_words(self) -> dict[str, _Word]:
        """Representative words of the residuals.

        Complexity
        ----------
        Determinisation, then the DFA cost.
        """
        return self.to_dfa().residual_words()

    def myhill_nerode_classes(self) -> dict[_Word, frozenset[State]]:
        """Myhill–Nerode classes of the language.

        Complexity
        ----------
        Determinisation, then the DFA cost.
        """
        return self.to_dfa().myhill_nerode_classes()

    def is_prefix_closed(self) -> bool:
        """Whether the language is prefix-closed.

        Complexity
        ----------
        O(2^|Q|) (determinisation).
        """
        return self.to_dfa().is_prefix_closed()

    def prefix_closed_sublanguage(self) -> ExtendedDFA:
        """Largest prefix-closed sublanguage (as a DFA).

        Complexity
        ----------
        O(2^|Q|) (determinisation).
        """
        return self.to_dfa().prefix_closed_sublanguage()
