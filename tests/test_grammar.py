import pytest

import oracle
from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedNFA
from automata_extensions.grammar import Grammar


def test_from_string_and_str():
    g = Grammar.from_string("S -> aS | b")
    assert g.nonterminals == frozenset({"S"}) and g.terminals == frozenset({"a", "b"})
    assert str(g) == "S -> aS | b"
    assert g.is_right_linear() and g.is_regular() and not g.is_left_linear()


def test_the_documented_example_accepts_aab():
    nfa = ExtendedNFA.from_grammar_string("S -> aS | b")
    assert nfa.accepts("aab") and nfa.accepts("b")
    assert not nfa.accepts("aa") and not nfa.accepts("ba")


def test_epsilon_and_unit_rules():
    nfa = ExtendedNFA.from_grammar_string("S -> A | ε\nA -> aA | a")
    assert nfa.accepts("") and nfa.accepts("aaa") and not nfa.accepts("b")


def test_left_linear_grammar():
    g = Grammar.from_string("S -> Sa | b")
    assert g.is_left_linear() and not g.is_right_linear()
    nfa = g.to_nfa()
    assert nfa.accepts("b") and nfa.accepts("baaa") and not nfa.accepts("ab")


def test_multi_letter_rules_make_chains():
    nfa = Grammar.from_string("S -> abS | c").to_nfa()
    assert nfa.accepts("ababc") and nfa.accepts("c") and not nfa.accepts("ab")


def test_non_regular_grammar_is_rejected_by_to_nfa():
    with pytest.raises(ValueError):
        Grammar.from_string("S -> aSb | ε").to_nfa()


def test_invalid_grammars():
    with pytest.raises(ValueError):
        Grammar({"S"}, {"a"}, [], "T")
    with pytest.raises(ValueError):
        Grammar.from_string("S aS")


@pytest.mark.parametrize("name", ["fig_3_1_a", "fig_3_1_d", "fig_7_1_a", "fig_8_1_a", "fig_73_b",
                                  "table_6_1_c"])
def test_automaton_grammar_round_trips(name):
    fa = course_automata()[name]
    ref = oracle.language(fa, 6)
    right = fa.to_grammar()
    assert right.is_right_linear()
    assert oracle.language(right.to_nfa(), 6, fa.input_symbols) == ref
    left = fa.to_left_grammar()
    assert left.is_left_linear()
    assert oracle.language(left.to_nfa(), 6, fa.input_symbols) == ref
    for w in list(oracle.words(fa.input_symbols, 4)):
        assert right.accepts(w) == fa.accepts(w)


def test_derivation_tree_sequence_matches_the_documentation(d):
    tree = d.derivation_tree("aaa")
    assert tree.sequence() == "0 => a1 => aa2 => aaa0 => aaa"
    assert tree.word() == "aaa" and tree.height() == 3
    assert tree.leftmost_derivation().word() == "aaa"
    with pytest.raises(ValueError):
        d.derivation_tree("aa")


def test_derivations_and_rendering():
    g = Grammar.from_string("S -> aSb | ab")
    tree = g.parse("aabb")
    assert tree is not None and tree.word() == "aabb"
    assert tree.leftmost_derivation().sequence() == "S => aSb => aabb"
    assert tree.rightmost_derivation().sequence() == "S => aSb => aabb"
    assert tree.to_bracket() == "[S [a] [S [a] [b]] [b]]"
    assert tree.draw().splitlines()[0] == "S"
    assert "digraph" in tree.to_dot() and tree.to_svg().startswith("<svg")


def test_leftmost_and_rightmost_differ():
    g = Grammar.from_string("S -> AB\nA -> a\nB -> b")
    tree = g.parse("ab")
    assert tree.leftmost_derivation().sequence() == "S => AB => aB => ab"
    assert tree.rightmost_derivation().sequence() == "S => AB => Ab => ab"


def test_context_free_parsing():
    g = Grammar.from_string("S -> aSb | ε")
    assert g.accepts("") and g.accepts("aabb") and not g.accepts("aab") and not g.accepts("ba")
    assert g.parse("aab") is None


def test_left_recursion_and_unit_cycles_terminate():
    expr = Grammar.from_string("E -> E+T | T\nT -> a")
    assert expr.accepts("a+a+a") and not expr.accepts("a+")
    cyc = Grammar.from_string("S -> A | a\nA -> S")
    assert cyc.accepts("a") and not cyc.accepts("aa")
    eps = Grammar.from_string("S -> SS | ε | a")
    assert eps.accepts("") and eps.accepts("aaa")


def test_tokens_as_lists():
    g = Grammar.from_string("S -> if S | go")
    assert g.accepts(["if", "if", "go"]) and not g.accepts(["go", "go"])
