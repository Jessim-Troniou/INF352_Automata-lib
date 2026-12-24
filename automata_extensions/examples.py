"""The automata of the course figures, ready to use (and used by the test-suite).

Each entry is described compactly: states and letters are single characters and an
edge is written as three characters ``<source><letter><target>``; ``~`` stands for ε.
``course_automata()`` returns a dict ``name -> ExtendedDFA | ExtendedNFA``.

>>> from automata_extensions.examples import course_automata
>>> course_automata()["fig_3_1_a"].accepts("aab")
False
>>> course_automata()["fig_3_1_a"].accepts("aa")
True
"""
from __future__ import annotations

from typing import Dict, Union

from .fa import ExtendedDFA, ExtendedNFA
from .utils import EPSILON, make_dfa, make_nfa

# name: (kind, states, alphabet, initial, finals, edges)
_SPECS = {
    "fig_3_1_a": ("dfa", "123", "ab", "1", "2", "1a2 1b3 2a2 2b3 3a3 3b3"),
    "fig_3_1_b": ("dfa", "123", "ab", "1", "3", "1a2 1b1 2a3 2b2 3a3 3b3"),
    "fig_3_1_c": ("nfa", "123", "ab", "1", "3", "1a2 2a3 3a3 3b3"),
    "fig_3_1_d": ("dfa", "123", "ab", "1", "2", "1a2 1b1 2a3 2b2 3a1 3b3"),
    "fig_3_1_e": ("nfa", "123", "a", "1", "2", "1a2 2a3 3a1"),
    "fig_3_1_f": ("nfa", "123", "ab", "1", "2", "1a2 1b3 2a3 2b1 3a1 3b2"),
    "fig_4_1_a": ("nfa", "012", "ab", "0", "0", "0a2 0b1 1a0 1b0 2a1"),
    "fig_4_1_b": ("nfa", "0", "ab", "0", "0", "0b0"),
    "fig_4_1_c": ("nfa", "0", "ab", "0", "0", "0a0"),
    "table_6_1_a": ("dfa", "01234", "ab", "0", "3", "0a0 0b1 1a2 1b3 2a2 2b3 3a2 3b4 4a0 4b1"),
    "table_6_1_b": ("dfa", "12345678", "ab", "1", "4",
                    "1a3 1b8 2a3 2b1 3a8 3b2 4a5 4b6 5a6 5b2 6a7 6b8 7a6 7b4 8a5 8b8"),
    "table_6_1_c": ("dfa", "012345", "ab", "0", "024",
                    "0a1 0b3 1a2 1b3 2a5 2b2 3a4 3b1 4a5 4b4 5a5 5b5"),
    "fig_6_1_a": ("dfa", "1234", "ab", "1", "34", "1a2 1b1 2a2 2b3 3a4 3b3 4a4 4b3"),
    "fig_6_1_b": ("dfa", "1234", "ab", "1", "14", "1a2 1b1 2a2 2b4 3a3 3b1 4a3 4b4"),
    "fig_6_2_a": ("nfa", "12345", "01", "1", "15", "11" "2 20" "5 21" "3 50" "3 51" "4 40" "5"),
    "fig_6_2_b": ("nfa", "012", "01", "0", "0", "0" "11 10" "0 11" "2"),
    "fig_6_3_a": ("dfa", "1234", "ab", "1", "234", "1a3 1b2 2a1 2b1 3a2 3b4 4a4 4b4"),
    "fig_6_3_b": ("nfa", "12345", "01", "1", "15", "11" "2 20" "5 21" "3 50" "3 51" "4 40" "5"),
    "table_7_1_a": ("nfa", "012345", "ab", "0", "4",
                    "0a1 0a2 0a3 0a4 0a5 1a2 1a3 1b4 2a0 2a1 2a4 2b1 2b2 2b3 "
                    "3a0 3b1 3b2 3b5 4a1 5a2 5b2 5b3 5b5"),
    "table_7_1_b": ("nfa", "012345", "ab", "0", "034", "0a1 0a2 1b3 2b4 3a5 5b0"),
    "fig_7_1_a": ("nfa", "123", "ab", "1", "3", "1a1 1a2 1b1 2a3 2b3"),
    "fig_7_1_b": ("nfa", "123", "ab", "1", "1", "1b2 1b3 2a1 2b3"),
    "fig_7_1_c": ("nfa", "123", "ab", "1", "3", "1a1 1a2 2b2 2b3"),
    "fig_7_2_a": ("nfa", "123", "ab", "1", "1", "1a3 1b2 2b3 2a1 2a3 3a3 3b3"),
    "fig_7_2_b": ("nfa", "123", "ab", "1", "1", "1b2 1b3 2b3 2a1"),
    "fig_7_2_c": ("nfa", "123", "ab", "1", "3", "1a1 1a2 2b2 2b3"),
    "fig_7_3_a": ("nfa", "12", "ab", "1", "2", "1a1 1a2 1b1 2a2 2b2"),
    "fig_7_3_b": ("dfa", "123", "ab", "1", "1", "1a2 1b3 2a3 2b1 3a1 3b3"),
    "fig_7_3_c": ("nfa", "ab", "ab", "a", "ab", "aaa aab aba abb baa bab bba bbb"),
    "fig_8_1_a": ("nfa", "01234", "ab", "0", "1234", "0a1 0~3 1a2 1b0 2b1 3a4 4b3 4~2"),
    "fig_8_1_b": ("nfa", "1234", "abc", "1", "123",
                  "1a1 1a4 1b2 1b4 1~1 2a2 2b2 2b4 2c2 2~4 3c3 4a3 4a4 4b4 4c4"),
    "fig_10_1_a": ("nfa", "123", "ab", "1", "3", "1b2 2a3 3a3 3b3"),
    "fig_10_1_b": ("nfa", "12", "ab", "1", "1", "1a2 1b1 2a1 2b2"),
    "fig_10_1_c": ("nfa", "1234", "ab", "1", "4", "1a1 1a2 1b1 2b3 3b4"),
    "fig_10_1_d": ("nfa", "123", "ab", "1", "2", "1a3 1b2 2a1 2b3 3a2 3b1"),
    "fig_10_2_a": ("nfa", "0123", "ab", "0", "012", "0b0 0a1 1a1 1b2 2a3 2b0 3a3 3b3"),
    "fig_10_2_b": ("nfa", "01234", "ab", "0", "0123",
                   "0b0 0a1 1a1 1b2 2a3 2b0 3a4 3b1 4a4 4b4"),
    "fig_10_2_c": ("nfa", "123", "ab", "1", "3", "1a2 1b1 2a3 2b1 3a3 3b2"),
    "fig_10_2_d": ("nfa", "123", "ab", "1", "3", "1a2 1b3 2a1 2b3 3a2 3b1"),
    "fig_73_a": ("nfa", "i0123456", "ab", "i", "25",
                 "ia4 ib" "i i~0 0a1 1b2 2a3 3a3 3b3 4b5 5a4 5b6 6a6 6b6"),
    "fig_73_b": ("nfa", "012345", "ab", "0", "2", "0a4 0~1 1a2 2b3 3a3 4b5 5b5"),
}


def _edges(text: str):
    """Decode the compact sequence of three-character edge descriptions."""
    tokens = text.replace(" ", "")
    if len(tokens) % 3:
        raise ValueError("malformed edge list: %r" % text)
    return [(tokens[i], tokens[i + 1], tokens[i + 2]) for i in range(0, len(tokens), 3)]


def _build(name: str):
    """Build a course automaton, translating the epsilon marker."""
    kind, states, alphabet, initial, finals, edges = _SPECS[name]
    triples = [(p, EPSILON if a == "~" else a, q) for p, a, q in _edges(edges)]
    if kind == "dfa":
        table: Dict = {q: {} for q in states}
        for p, a, q in triples:
            table[p][a] = q
        return make_dfa(states, alphabet, table, initial, finals)
    nfa: Dict = {q: {} for q in states}
    for p, a, q in triples:
        nfa[p].setdefault(a, set()).add(q)
    return make_nfa(states, alphabet, nfa, initial, finals)


def course_automata() -> Dict[str, Union[ExtendedDFA, ExtendedNFA]]:
    """Return every automaton of the course, keyed by figure/table name.

    Complexity
    ----------
    O(total size of the catalogue).
    """
    return {name: _build(name) for name in _SPECS}
