"""Regular expressions as an immutable abstract syntax tree (AST).

The library ``automata-lib`` only manipulates regular expressions as strings.
This module adds a real AST with:

* *smart constructors* (:func:`union`, :func:`concat`, :func:`star`) that apply
  the usual identities (``∅|r = r``, ``εr = r``, ``∅r = ∅``, ``(r*)* = r*``,
  associativity, commutativity and idempotence of ``|``).  Two expressions that
  are *similar* in Brzozowski's sense therefore become the *same* object, which
  is what makes the set of derivatives finite;
* ``nullable()`` and Brzozowski ``derivative()`` (exercise 49 of the project);
* ``simplify()``, ``accepts()``, ``to_nfa()`` and ``to_dfa()``.

Syntax of the textual form (see :func:`parse_regex`): ``|`` union, juxtaposition
for concatenation, ``* + ?`` postfix operators, parentheses, ``()`` for the empty
word and ``∅`` for the empty language.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import TYPE_CHECKING, Dict, FrozenSet, Iterable, Optional, Sequence, Tuple

if TYPE_CHECKING:
    from ..fa.dfa import ExtendedDFA
    from ..fa.nfa import ExtendedNFA

_SPECIAL = set("|*+?()∅\\")


class Regex:
    """Abstract base class of regular-expression nodes."""

    __slots__ = ()

    # --- to be provided by the nodes ------------------------------------
    def nullable(self) -> bool:
        """Return ``True`` iff the empty word belongs to the language.

        Complexity
        ----------
        O(size of the expression).
        """
        raise NotImplementedError

    def derivative(self, symbol: str) -> "Regex":
        """Return the Brzozowski derivative ``symbol⁻¹ L`` as a regex.

        Complexity
        ----------
        O(size of the expression).
        """
        raise NotImplementedError

    def symbols(self) -> FrozenSet[str]:
        """Return the set of letters occurring in the expression.

        Complexity
        ----------
        O(size of the expression).
        """
        raise NotImplementedError

    def size(self) -> int:
        """Return the number of AST nodes.

        Complexity
        ----------
        O(size of the expression).
        """
        raise NotImplementedError

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        raise NotImplementedError

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        raise NotImplementedError

    # --- generic services -------------------------------------------------
    def __str__(self) -> str:
        """Return the textual expression using the precedence of its operators."""
        return self._text()

    def __repr__(self) -> str:
        """Show the expression in a diagnostic representation."""
        return "Regex(%r)" % self._text()

    def __or__(self, other: "Regex") -> "Regex":
        """Build the normalised union of two expressions."""
        return union(self, other)

    def union(self, other: "Regex") -> "Regex":
        """Return ``self | other`` (normalised).

        Complexity
        ----------
        O(n log n) for n alternatives.
        """
        return union(self, other)

    def concat(self, other: "Regex") -> "Regex":
        """Return the concatenation ``self other`` (normalised).

        Complexity
        ----------
        O(n) for n factors.
        """
        return concat(self, other)

    def star(self) -> "Regex":
        """Return the Kleene star ``self*`` (normalised).

        Complexity
        ----------
        O(1) plus the cost of the identities applied.
        """
        return star(self)

    def derivative_word(self, word: Sequence[str]) -> "Regex":
        """Derive successively by every letter of ``word``.

        Complexity
        ----------
        O(|word| · cost of one derivative).
        """
        r = self
        for a in word:
            r = r.derivative(a)
        return r

    def accepts(self, word: Sequence[str]) -> bool:
        """Return ``True`` iff ``word`` is in the language (``w ∈ L ⇔ ε ∈ w⁻¹L``).

        Complexity
        ----------
        O(|word| · size of the derivatives).
        """
        return self.derivative_word(word).nullable()

    def simplify(self) -> "Regex":
        """Return the normal form obtained by rebuilding with the smart constructors.

        Complexity
        ----------
        O(size of the expression · log).
        """
        return _rebuild(self)

    def _alphabet(self, input_symbols: Optional[Iterable[str]]) -> FrozenSet[str]:
        """Validate a supplied alphabet before constructing any automaton."""
        letters = self.symbols()
        if input_symbols is None:
            return letters
        alphabet = frozenset(input_symbols)
        if missing := letters - alphabet:
            raise ValueError("letters %s of the regex are not in the alphabet" % sorted(missing))
        return alphabet

    def all_derivatives(self, input_symbols: Optional[Iterable[str]] = None) -> FrozenSet["Regex"]:
        """Return every distinct derivative ``w⁻¹ L`` (this set is finite).

        Complexity
        ----------
        O(#derivatives · |Σ| · cost of one derivative).
        """
        alphabet = sorted(self._alphabet(input_symbols))
        start = self.simplify()
        seen = {start}
        queue = deque([start])
        while queue:
            r = queue.popleft()
            for a in alphabet:
                d = r.derivative(a)
                if d not in seen:
                    seen.add(d)
                    queue.append(d)
        return frozenset(seen)

    def to_dfa(self, input_symbols: Optional[Iterable[str]] = None) -> ExtendedDFA:
        """Build the complete DFA of the *derivatives* (Brzozowski's construction).

        The states are the regexes ``w⁻¹ L`` (with unique display names), the
        final ones are the nullable ones.

        Complexity
        ----------
        O(#derivatives · |Σ| · cost of one derivative).
        """
        from ..utils import make_dfa

        alphabet = self._alphabet(input_symbols)
        start = self.simplify()
        names: Dict[Regex, str] = {start: str(start)}
        used = {names[start]}
        queue = deque([start])
        table: Dict[str, Dict[str, str]] = {}
        while queue:
            r = queue.popleft()
            row: Dict[str, str] = {}
            for a in sorted(alphabet):
                d = r.derivative(a)
                if d not in names:
                    # A token "go" and the sequence ("g", "o") print alike.
                    label = str(d)
                    if label in used:
                        suffix = len(used)
                        while f"{label} #{suffix}" in used:
                            suffix += 1
                        label = f"{label} #{suffix}"
                    names[d] = label
                    used.add(label)
                    queue.append(d)
                row[a] = names[d]
            table[names[r]] = row
        finals = {name for r, name in names.items() if r.nullable()}
        return make_dfa(names.values(), alphabet, table, names[start], finals)

    def to_nfa(self, input_symbols: Optional[Iterable[str]] = None) -> ExtendedNFA:
        """Build the epsilon-NFA of Thompson's construction.

        Complexity
        ----------
        O(size of the expression).
        """
        from ..fa.nfa import ExtendedNFA

        return ExtendedNFA.from_regex(self, input_symbols=input_symbols)


def _wrap(r: Regex, min_prec: int) -> str:
    """Add parentheses if the parent operator requires tighter binding."""
    text = r._text()
    return "(" + text + ")" if r._prec() < min_prec else text


@dataclass(frozen=True, repr=False)
class Empty(Regex):
    """The empty language ``∅``."""

    def nullable(self) -> bool:
        """The empty language contains no word."""
        return False

    def derivative(self, symbol: str) -> Regex:
        """No prefix of any word can be read."""
        return EMPTY

    def symbols(self) -> FrozenSet[str]:
        """The empty language uses no letters."""
        return frozenset()

    def size(self) -> int:
        """Count the empty-language leaf."""
        return 1

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 3

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        return "∅"


@dataclass(frozen=True, repr=False)
class Epsilon(Regex):
    """The language ``{ε}`` containing only the empty word."""

    def nullable(self) -> bool:
        """This language consists solely of the empty word."""
        return True

    def derivative(self, symbol: str) -> Regex:
        """Reading any letter leaves the empty language."""
        return EMPTY

    def symbols(self) -> FrozenSet[str]:
        """The empty word uses no letters."""
        return frozenset()

    def size(self) -> int:
        """Count the empty-word leaf."""
        return 1

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 3

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        return "()"


@dataclass(frozen=True, repr=False)
class Symbol(Regex):
    """A single letter."""

    char: str

    def nullable(self) -> bool:
        """A letter consumes exactly one symbol."""
        return False

    def derivative(self, symbol: str) -> Regex:
        """Return ε on a match and the empty language otherwise."""
        return EPS if symbol == self.char else EMPTY

    def symbols(self) -> FrozenSet[str]:
        """Return the singleton alphabet of this leaf."""
        return frozenset([self.char])

    def size(self) -> int:
        """Count the letter leaf."""
        return 1

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 3

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        if self.char in _SPECIAL or self.char.isspace():
            return "\\" + self.char
        return self.char


@dataclass(frozen=True, repr=False)
class Union(Regex):
    """n-ary union, kept flat, duplicate-free and sorted (ACI normal form)."""

    parts: Tuple[Regex, ...]

    def nullable(self) -> bool:
        """Check whether at least one alternative accepts ε."""
        return any(p.nullable() for p in self.parts)

    def derivative(self, symbol: str) -> Regex:
        """Differentiate each alternative and take their union."""
        return union(*(p.derivative(symbol) for p in self.parts))

    def symbols(self) -> FrozenSet[str]:
        """Combine the alphabets of the alternatives."""
        return frozenset().union(*(p.symbols() for p in self.parts))

    def size(self) -> int:
        """Count the union node and its alternatives."""
        return 1 + sum(p.size() for p in self.parts)

    def _has_epsilon(self) -> bool:
        """Check for an explicit empty-word alternative in this union."""
        return any(isinstance(p, Epsilon) for p in self.parts)

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 2 if self._has_epsilon() else 0

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        if self._has_epsilon():
            rest = union(*(p for p in self.parts if not isinstance(p, Epsilon)))
            return _wrap(rest, 3) + "?"
        return "|".join(_wrap(p, 1) for p in self.parts)


@dataclass(frozen=True, repr=False)
class Concat(Regex):
    """n-ary concatenation, kept flat (no ``ε`` and no ``∅`` inside)."""

    parts: Tuple[Regex, ...]

    def nullable(self) -> bool:
        """Check whether all factors accept ε."""
        return all(p.nullable() for p in self.parts)

    def derivative(self, symbol: str) -> Regex:
        """Apply the product rule, continuing past nullable factors."""
        first, rest = self.parts[0], concat(*self.parts[1:])
        result = concat(first.derivative(symbol), rest)
        if first.nullable():
            result = union(result, rest.derivative(symbol))
        return result

    def symbols(self) -> FrozenSet[str]:
        """Combine the alphabets of the factors."""
        return frozenset().union(*(p.symbols() for p in self.parts))

    def size(self) -> int:
        """Count the concatenation node and its factors."""
        return 1 + sum(p.size() for p in self.parts)

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 1

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        return "".join(_wrap(p, 2) for p in self.parts)


@dataclass(frozen=True, repr=False)
class Star(Regex):
    """Kleene star."""

    inner: Regex

    def nullable(self) -> bool:
        """Zero repetitions always accept ε."""
        return True

    def derivative(self, symbol: str) -> Regex:
        """Append the star to the derivative of its operand."""
        return concat(self.inner.derivative(symbol), self)

    def symbols(self) -> FrozenSet[str]:
        """Return the alphabet of the repeated expression."""
        return self.inner.symbols()

    def size(self) -> int:
        """Count the star node and its operand."""
        return 1 + self.inner.size()

    def _prec(self) -> int:
        """Return the binding strength used to decide when parentheses are needed."""
        return 2

    def _text(self) -> str:
        """Format this expression without any outer grouping added by its parent."""
        return _wrap(self.inner, 3) + "*"


EMPTY = Empty()
EPS = Epsilon()


def union(*regexes: Regex) -> Regex:
    """Smart union: flatten, drop ``∅``, deduplicate, sort, absorb ``ε`` if possible.

    Complexity
    ----------
    O(n log n) for n alternatives.
    """
    flat = []
    for r in regexes:
        flat.extend(r.parts if isinstance(r, Union) else [r])
    flat = [r for r in flat if not isinstance(r, Empty)]
    unique = sorted(set(flat), key=lambda r: (r._text(), type(r).__name__))
    # ε is redundant when another alternative is already nullable.
    if any(isinstance(r, Epsilon) for r in unique) and any(
            r.nullable() and not isinstance(r, Epsilon) for r in unique):
        unique = [r for r in unique if not isinstance(r, Epsilon)]
    if not unique:
        return EMPTY
    if len(unique) == 1:
        return unique[0]
    return Union(tuple(unique))


def concat(*regexes: Regex) -> Regex:
    """Smart concatenation: flatten, drop ``ε``, absorb on ``∅``.

    Complexity
    ----------
    O(n) for n factors.
    """
    flat = []
    for r in regexes:
        flat.extend(r.parts if isinstance(r, Concat) else [r])
    if any(isinstance(r, Empty) for r in flat):
        return EMPTY
    flat = [r for r in flat if not isinstance(r, Epsilon)]
    if not flat:
        return EPS
    if len(flat) == 1:
        return flat[0]
    return Concat(tuple(flat))


def star(r: Regex) -> Regex:
    """Smart Kleene star: ``∅* = ε* = ε``, ``(r*)* = r*``, ``(ε|r)* = r*``.

    Complexity
    ----------
    O(1) plus the cost of the identities applied.
    """
    if isinstance(r, (Empty, Epsilon)):
        return EPS
    if isinstance(r, Star):
        return r
    if isinstance(r, Union) and r._has_epsilon():
        return star(union(*(p for p in r.parts if not isinstance(p, Epsilon))))
    return Star(r)


def plus(r: Regex) -> Regex:
    """``r+ = r r*``.

    Complexity
    ----------
    O(size of the expression).
    """
    return concat(r, star(r))


def optional(r: Regex) -> Regex:
    """``r? = ε | r``.

    Complexity
    ----------
    O(size of the expression).
    """
    return union(EPS, r)


def _rebuild(r: Regex) -> Regex:
    """Reconstruct an expression using the normalising constructors."""
    if isinstance(r, Union):
        return union(*(_rebuild(p) for p in r.parts))
    if isinstance(r, Concat):
        return concat(*(_rebuild(p) for p in r.parts))
    if isinstance(r, Star):
        return star(_rebuild(r.inner))
    return r
