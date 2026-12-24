"""Thompson's construction: regular expression → ε-NFA (item 51)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Iterable, List, Optional, Tuple, Union

from ...regex.ast import (Concat, Empty, Epsilon, Regex, Star, Symbol, Union as UnionNode)
from ...regex.parser import parse_regex
from ...utils import EPSILON, nfa_from_edges

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


def thompson(regex: Regex, edges: List[Tuple[str, str, str]],
             counter: List[int]) -> Tuple[str, str]:
    """Add the fragment of ``regex`` to ``edges`` and return its (start, end) states.

    Complexity
    ----------
    O(|regex|).
    """
    def new() -> str:
        name = "t%d" % counter[0]
        counter[0] += 1
        return name

    if isinstance(regex, Empty):
        return new(), new()
    if isinstance(regex, Epsilon):
        s, e = new(), new()
        edges.append((s, EPSILON, e))
        return s, e
    if isinstance(regex, Symbol):
        s, e = new(), new()
        edges.append((s, regex.char, e))
        return s, e
    if isinstance(regex, UnionNode):
        s, e = new(), new()
        for part in regex.parts:
            ps, pe = thompson(part, edges, counter)
            edges.append((s, EPSILON, ps))
            edges.append((pe, EPSILON, e))
        return s, e
    if isinstance(regex, Concat):
        start, end = thompson(regex.parts[0], edges, counter)
        for part in regex.parts[1:]:
            ps, pe = thompson(part, edges, counter)
            edges.append((end, EPSILON, ps))
            end = pe
        return start, end
    if isinstance(regex, Star):
        s, e = new(), new()
        is_, ie = thompson(regex.inner, edges, counter)
        edges.extend([(s, EPSILON, e), (s, EPSILON, is_), (ie, EPSILON, is_), (ie, EPSILON, e)])
        return s, e
    raise TypeError("unknown regex node %r" % (regex,))


class ThompsonMixin:
    """``from_regex`` for text or an explicit expression tree."""

    @classmethod
    def from_regex(
        cls, regex: Union[str, Regex], input_symbols: Optional[Iterable[str]] = None,
    ) -> ExtendedNFA:
        """Return the ε-NFA of Thompson's construction for ``regex``.

        Each operator adds at most two states and four ε-edges, so the automaton has
        O(|regex|) states.  ``regex`` is a string (see :func:`parse_regex`) or a
        :class:`Regex`.

        Complexity
        ----------
        O(|regex|).

        References
        ----------
        K. Thompson, *Regular expression search algorithm*, 1968.
        """
        node = parse_regex(regex) if isinstance(regex, str) else regex
        alphabet = node._alphabet(input_symbols)
        # For text in the common grammar, delegate the normalised expression.
        # AST input requests our explicit Thompson fragments. Empty languages
        # and literal metacharacters have different meanings in the two parsers.
        if isinstance(regex, str) and all(a.isalnum() and len(a) == 1 for a in alphabet):
            text = str(node)
            if "∅" not in text:
                return super().from_regex(text, input_symbols=alphabet)
        edges: List[Tuple[str, str, str]] = []
        counter = [0]
        start, end = thompson(node, edges, counter)
        states = ["t%d" % i for i in range(counter[0])]
        return nfa_from_edges(states, alphabet, edges, start, {end})
