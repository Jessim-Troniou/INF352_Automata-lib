"""Automaton → regular grammar and derivation trees (item 55, 56)."""
from __future__ import annotations

from typing import Dict, Union, Sequence

from ...grammar import Grammar, ParseTree, Rule
from ...utils import EPSILON, State, fresh_state, sorted_states, state_label, to_symbols


class GrammarMixin:
    """``to_grammar`` (right-linear), ``to_left_grammar`` and ``derivation_tree``."""

    def _nonterminal_names(self) -> Dict[State, str]:
        """Assign grammar symbols to states, renaming them in case of conflict."""
        names = {q: state_label(q) for q in self.states}
        clash = (len(set(names.values())) != len(names)
                 or set(names.values()) & set(map(str, self.input_symbols)))
        if clash:
            order = sorted_states(self.states)
            names = {}
            i = 0
            for q in order:
                while f"Q{i}" in self.input_symbols:
                    i += 1
                names[q] = f"Q{i}"
                i += 1
        return names

    def to_grammar(self) -> Grammar:
        """Return the equivalent right-linear grammar.

        States are non-terminals, an edge ``p -a-> q`` gives ``p -> a q`` (an ε-edge
        gives the unit rule ``p -> q``), and each final state ``f`` gives ``f -> ε``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        name = self._nonterminal_names()
        rules = []
        for p, a, q in self._symbolic_edges():
            rules.append(Rule(name[p], (name[q],) if a == EPSILON else (a, name[q])))
        for f in sorted_states(self._finals()):
            rules.append(Rule(name[f], ()))
        return Grammar(set(name.values()), set(self.input_symbols), rules, name[self._initial()])

    def to_left_grammar(self) -> Grammar:
        """Return the equivalent left-linear grammar (``q -> p a`` for each edge ``p -a-> q``).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        name = self._nonterminal_names()
        start = fresh_state(set(name.values()) | set(map(str, self.input_symbols)), "S")
        rules = [Rule(name[q], (name[p],) if a == EPSILON else (name[p], a))
                 for p, a, q in self._symbolic_edges()]
        rules.append(Rule(name[self._initial()], ()))
        rules.extend(Rule(start, (name[f],)) for f in sorted_states(self._finals()))
        return Grammar(set(name.values()) | {start}, set(self.input_symbols), rules, start)

    def derivation_tree(self, word: Union[str, Sequence[str]]) -> ParseTree:
        """Return a derivation tree of ``word`` in the grammar of the automaton.

        Raises
        ------
        ValueError
            If the word is not accepted.

        Complexity
        ----------
        Polynomial in |word| (see :meth:`Grammar.parse`).
        """
        tree = self.to_grammar().parse(to_symbols(word))
        if tree is None:
            raise ValueError("the word %r is not accepted" % (word,))
        return tree
