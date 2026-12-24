"""Context-free grammars, with a focus on regular (linear) grammars.

A :class:`Grammar` is a quadruple ``(N, T, P, S)``.  Every rule has a single
non-terminal on its left, so every grammar here is context-free; *regular*
grammars are the right-linear (or left-linear) ones and are exactly the
grammars equivalent to finite automata (project item 55).
"""
from __future__ import annotations

from collections import defaultdict
from typing import (TYPE_CHECKING, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple,
                    Union)

from ..utils import EPSILON, fresh_state, make_nfa
from .parse_tree import ParseTree, Rule

if TYPE_CHECKING:
    from ..fa.nfa import ExtendedNFA

Word = Union[str, Sequence[str]]
_EPS_NAMES = {"ε", "eps", "epsilon", "λ", "lambda", "ϵ", "''", '""'}


class Grammar:
    """Context-free grammar with frozen symbol sets and a tuple of rules.

    Parameters
    ----------
    nonterminals, terminals : iterable of str
        Disjoint sets of symbols.
    rules : iterable of :class:`Rule`
        Productions; the right side is a tuple of symbols (``()`` = ε).
    start : str
        The axiom, a member of ``nonterminals``.
    """

    def __init__(self, nonterminals: Iterable[str], terminals: Iterable[str],
                 rules: Iterable[Rule], start: str) -> None:
        """Freeze the symbol sets, deduplicate productions and validate the grammar."""
        self.nonterminals: FrozenSet[str] = frozenset(nonterminals)
        self.terminals: FrozenSet[str] = frozenset(terminals)
        seen: Dict[Rule, None] = {}
        for rule in rules:
            seen.setdefault(rule, None)
        self.rules: Tuple[Rule, ...] = tuple(seen)
        self.start = start
        self._validate()

    def _validate(self) -> None:
        """Check disjoint alphabets, the start symbol and every production."""
        if self.nonterminals & self.terminals:
            raise ValueError("terminals and non-terminals must be disjoint: %s"
                             % sorted(self.nonterminals & self.terminals))
        if self.start not in self.nonterminals:
            raise ValueError("the start symbol must be a non-terminal")
        allowed = self.nonterminals | self.terminals
        for rule in self.rules:
            if rule.lhs not in self.nonterminals:
                raise ValueError("left side %r is not a non-terminal" % rule.lhs)
            for symbol in rule.rhs:
                if symbol not in allowed:
                    raise ValueError("unknown symbol %r in rule %s" % (symbol, rule))

    # ------------------------------------------------------------------ text
    @classmethod
    def from_string(cls, text: str, start: Optional[str] = None) -> "Grammar":
        """Parse ``"S -> aS | b"`` (one rule group per line, ``|`` separates alternatives).

        Every symbol that appears on a left side is a non-terminal, all the
        others are terminals.  When no right side contains a space, symbols are
        read greedily (``aS`` = ``a`` then ``S``); as soon as one right side
        contains a space, *all* right sides are split on spaces (multi-letter
        terminals such as ``if`` then become possible).
        ``ε`` / ``eps`` / an empty alternative denote the empty word.

        Complexity
        ----------
        O(|text| · |N|).
        """
        raw: List[Tuple[str, List[str]]] = []
        for line in text.strip().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            lhs, sep, rhs = line.replace("→", "->").partition("->")
            if not sep:
                raise ValueError("missing '->' in %r" % line)
            raw.append((lhs.strip(), [alt.strip() for alt in rhs.split("|")]))
        nonterminals = {lhs for lhs, _ in raw}
        names = sorted(nonterminals, key=lambda s: (-len(s), s))
        spaced = any(ch.isspace() for _, alts in raw for alt in alts for ch in alt)
        rules: List[Rule] = []
        terminals = set()
        for lhs, alternatives in raw:
            for alt in alternatives:
                tokens: List[str] = []
                if alt and alt not in _EPS_NAMES:
                    if spaced:
                        tokens = alt.split()
                    else:
                        i = 0
                        while i < len(alt):
                            for name in names:
                                if alt.startswith(name, i):
                                    tokens.append(name)
                                    i += len(name)
                                    break
                            else:
                                tokens.append(alt[i])
                                i += 1
                rules.append(Rule(lhs, tuple(tokens)))
                terminals.update(t for t in tokens if t not in nonterminals)
        return cls(nonterminals, terminals, rules, start or raw[0][0])

    def __str__(self) -> str:
        """Group alternatives by their left-hand non-terminal."""
        groups: Dict[str, List[str]] = defaultdict(list)
        for rule in self.rules:
            groups[rule.lhs].append(_rhs_text(rule.rhs))
        order = [self.start] + sorted(n for n in groups if n != self.start)
        return "\n".join("%s -> %s" % (n, " | ".join(groups[n])) for n in order if n in groups)

    def __repr__(self) -> str:
        """Return a diagnostic representation of the grammar."""
        return "Grammar(start=%r, rules=%d)" % (self.start, len(self.rules))

    # --------------------------------------------------------- classification
    def is_right_linear(self) -> bool:
        """Every right side has its non-terminals only in last position (at most one).

        Complexity
        ----------
        O(total length of the rules).
        """
        return all(all(s not in self.nonterminals for s in r.rhs[:-1]) for r in self.rules)

    def is_left_linear(self) -> bool:
        """Every right side has its non-terminals only in first position (at most one).

        Complexity
        ----------
        O(total length of the rules).
        """
        return all(all(s not in self.nonterminals for s in r.rhs[1:]) for r in self.rules)

    def is_regular(self) -> bool:
        """Return ``True`` iff the grammar is right-linear or left-linear.

        Complexity
        ----------
        O(total length of the rules).
        """
        return self.is_right_linear() or self.is_left_linear()

    def mirror(self) -> "Grammar":
        """Reverse every right side (the language becomes its mirror image).

        Complexity
        ----------
        O(total length of the rules).
        """
        return Grammar(self.nonterminals, self.terminals,
                       [Rule(r.lhs, tuple(reversed(r.rhs))) for r in self.rules], self.start)

    # ------------------------------------------------------------ conversions
    def to_nfa(self) -> ExtendedNFA:
        """Convert a regular grammar into an :class:`ExtendedNFA`.

        Non-terminals become states, ``A -> aB`` an edge ``A -a-> B``,
        ``A -> a`` an edge to a fresh final state, ``A -> ε`` makes ``A`` final
        and a unit rule ``A -> B`` an ε-edge.  Left-linear grammars are handled
        by mirroring, converting and reversing the automaton.

        Complexity
        ----------
        O(total length of the rules).
        """
        if self.is_right_linear():
            return self._right_linear_nfa()
        if self.is_left_linear():
            return self.mirror()._right_linear_nfa().reverse()
        raise ValueError("the grammar is not regular (neither left- nor right-linear)")

    def _right_linear_nfa(self):
        """Convert a right-linear grammar into an equivalent NFA."""
        states = set(self.nonterminals)
        final = fresh_state(states, "F")
        states.add(final)
        finals = {final}
        edges: Dict[str, Dict[str, set]] = defaultdict(lambda: defaultdict(set))
        for number, rule in enumerate(self.rules):
            body = rule.rhs
            if body and body[-1] in self.nonterminals:
                letters, target = body[:-1], body[-1]
            else:
                letters, target = body, None
            if not letters:
                if target is None:
                    finals.add(rule.lhs)
                else:
                    edges[rule.lhs][EPSILON].add(target)
                continue
            current = rule.lhs
            for k, letter in enumerate(letters):
                if k == len(letters) - 1:
                    nxt = target if target is not None else final
                else:
                    nxt = fresh_state(states, "%s_%d_%d" % (rule.lhs, number, k))
                    states.add(nxt)
                edges[current][letter].add(nxt)
                current = nxt
        return make_nfa(states, self.terminals, edges, self.start, finals)

    # ---------------------------------------------------------------- parsing
    def accepts(self, word: Word) -> bool:
        """Return ``True`` iff the word is generated by the grammar.

        Complexity
        ----------
        Same as :meth:`parse`.
        """
        return self.parse(word) is not None

    def parse(self, word: Word) -> Optional[ParseTree]:
        """Return *a* derivation tree of ``word`` or ``None``.

        Bottom-up chart: ``chart[(X, i, j)]`` records a rule and the cut points
        proving ``X =>* word[i:j]``.  Entries are created in increasing span
        length, and inside one span until a fixed point is reached, which
        handles ε-rules, unit rules and left recursion.

        Complexity
        ----------
        Polynomial in |word| for a fixed grammar (about O(n^(k+2)) where k is the
        longest right side); intended for teaching-size inputs.
        """
        tokens = tuple(word)
        n = len(tokens)
        chart: Dict[Tuple[str, int, int], Tuple[Rule, Tuple[int, ...]]] = {}
        for length in range(n + 1):
            for i in range(n - length + 1):
                j = i + length
                changed = True
                while changed:
                    changed = False
                    for rule in self.rules:
                        if (rule.lhs, i, j) in chart:
                            continue
                        cuts = self._cuts(rule.rhs, i, j, tokens, chart)
                        if cuts is not None:
                            chart[(rule.lhs, i, j)] = (rule, cuts)
                            changed = True
        if (self.start, 0, n) not in chart:
            return None
        return self._tree(self.start, 0, n, tokens, chart)

    def _cuts(self, symbols: Tuple[str, ...], i: int, j: int, tokens: Tuple[str, ...],
              chart) -> Optional[Tuple[int, ...]]:
        """Find token boundaries that match the right-hand side in the parse chart."""
        def search(k: int, pos: int) -> Optional[List[int]]:
            if k == len(symbols):
                return [pos] if pos == j else None
            symbol = symbols[k]
            if symbol in self.terminals:
                if pos < j and tokens[pos] == symbol:
                    rest = search(k + 1, pos + 1)
                    return None if rest is None else [pos] + rest
                return None
            for end in range(pos, j + 1):
                if (symbol, pos, end) in chart:
                    rest = search(k + 1, end)
                    if rest is not None:
                        return [pos] + rest
            return None

        found = search(0, i)
        return None if found is None else tuple(found)

    def _tree(self, symbol: str, i: int, j: int, tokens, chart) -> ParseTree:
        """Reconstruct a derivation tree from the rules and spans in the chart."""
        rule, cuts = chart[(symbol, i, j)]
        children = []
        for k, sym in enumerate(rule.rhs):
            if sym in self.terminals:
                children.append(ParseTree(sym, terminal=True))
            else:
                children.append(self._tree(sym, cuts[k], cuts[k + 1], tokens, chart))
        return ParseTree(symbol, tuple(children), False, rule)


def _rhs_text(rhs: Tuple[str, ...]) -> str:
    """Format a production body, separating long tokens with spaces."""
    if not rhs:
        return "ε"
    return "".join(rhs) if all(len(s) == 1 for s in rhs) else " ".join(rhs)
