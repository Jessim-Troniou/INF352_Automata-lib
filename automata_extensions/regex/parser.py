"""Recursive-descent parser for regular expressions.

Grammar (``|`` has the lowest priority, ``*`` the highest)::

    union   -> concat ( '|' concat )*
    concat  -> repeat*                      (empty = the empty word)
    repeat  -> atom ( '*' | '+' | '?' )*
    atom    -> letter | '(' union ')' | '∅' | '\\' any-char

Unescaped whitespace is ignored.  Complexity: O(n) for a text of length n.
"""
from __future__ import annotations

from .ast import (EMPTY, Regex, Symbol, concat, optional, plus, star, union)


class RegexSyntaxError(ValueError):
    """Raised when the text is not a well-formed regular expression."""


class _Parser:
    def __init__(self, text: str) -> None:
        # Consume escapes in pairs so an escaped backslash cannot quote the
        # next space. Leave a dangling backslash for parse_atom to diagnose.
        chars = iter(text)
        parts = []
        for char in chars:
            if not char.isspace():
                parts.append(char)
            if char == "\\":
                parts.append(next(chars, ""))
        self.text = "".join(parts)
        self.pos = 0

    def peek(self):
        return self.text[self.pos] if self.pos < len(self.text) else None

    def advance(self) -> str:
        char = self.text[self.pos]
        self.pos += 1
        return char

    def parse_union(self) -> Regex:
        parts = [self.parse_concat()]
        while self.peek() == "|":
            self.advance()
            parts.append(self.parse_concat())
        return union(*parts)

    def parse_concat(self) -> Regex:
        items = []
        while self.peek() not in (None, "|", ")"):
            items.append(self.parse_repeat())
        return concat(*items)

    def parse_repeat(self) -> Regex:
        node = self.parse_atom()
        while self.peek() in ("*", "+", "?"):
            op = self.advance()
            node = star(node) if op == "*" else plus(node) if op == "+" else optional(node)
        return node

    def parse_atom(self) -> Regex:
        char = self.peek()
        if char == "(":
            self.advance()
            node = self.parse_union()
            if self.peek() != ")":
                raise RegexSyntaxError("missing ')' at position %d" % self.pos)
            self.advance()
            return node
        if char == "∅":
            self.advance()
            return EMPTY
        if char == "\\":
            self.advance()
            if self.peek() is None:
                raise RegexSyntaxError("dangling escape at end of expression")
            return Symbol(self.advance())
        if char in ("*", "+", "?"):
            raise RegexSyntaxError("operator %r without operand at position %d" % (char, self.pos))
        return Symbol(self.advance())


def parse_regex(text: str) -> Regex:
    """Parse ``text`` into a normalised :class:`Regex`.

    Raises
    ------
    RegexSyntaxError
        On unbalanced parentheses or an operator without operand.

    Complexity
    ----------
    O(n) for a text of length n.
    """
    parser = _Parser(text)
    node = parser.parse_union()
    if parser.pos != len(parser.text):
        raise RegexSyntaxError("unexpected %r at position %d" % (parser.peek(), parser.pos))
    return node
