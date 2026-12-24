"""Regression cases for alphabets that contain at least one multi-character symbol."""
from itertools import product

import pytest

from automata_extensions import ExtendedDFA
from automata_extensions.regex import Symbol, concat, union


def machine(final_states):
    """Recognise selected prefixes, keeping 'go' separate from 'g' followed by 'o'."""
    alphabet = {'g', 'o', 'go'}
    transitions = {i: {a: 4 for a in alphabet} for i in range(5)}
    transitions[0].update({'go': 1, 'g': 2})
    transitions[2]['o'] = 3
    transitions[3]['go'] = 1
    return ExtendedDFA(states=set(transitions), input_symbols=alphabet, initial_state=0,
                       transitions=transitions, final_states=final_states)


def test_returned_counterexample_can_be_replayed():
    a, b = machine({1}), machine(set())
    word = a.counterexample(b)
    assert a.accepts(word) and not b.accepts(word)
    assert tuple(word) == ('go',)


def test_distinguishing_suffix_can_be_replayed():
    a = machine({1})
    word = a.distinguishing_word(0, 4)
    assert a.accepts(word)
    assert tuple(word) == ('go',)


def test_residual_representatives_are_distinct():
    a = machine({1})
    residual = a.residual_automaton()
    assert len(a.myhill_nerode_classes()) == len(residual.states) == 5
    for target, word in a.residual_words().items():
        assert residual.states_trace(word)[-1] == {target}


def test_monoid_respects_token_boundaries():
    a = machine({1})
    m = a.syntactic_monoid()
    assert m.transformation(('go',)) != m.transformation(('g', 'o'))
    table = m.table()
    assert len(set(m.words())) == len(m)
    for i, u in enumerate(m.words()):
        for j, v in enumerate(m.words()):
            assert m.transformation(table[i][j]) == m.transformation(tuple(u) + tuple(v))
    assert m.idempotents() and not m.is_commutative()


@pytest.mark.parametrize('method', ['to_grammar', 'to_left_grammar'])
def test_nonterminal_names_avoid_alphabet(method):
    d = ExtendedDFA(states={'x'}, input_symbols={'x', 'Q0', 'Q1'}, initial_state='x',
                    final_states={'x'}, transitions={'x': {'x': 'x', 'Q0': 'x', 'Q1': 'x'}})
    grammar = getattr(d, method)()
    assert grammar.terminals.isdisjoint(grammar.nonterminals)
    assert grammar.to_nfa().is_equivalent(d)


def test_equal_printed_derivatives_may_describe_different_words():
    r = union(concat(Symbol('x'), Symbol('go')),
              concat(Symbol('y'), Symbol('g'), Symbol('o')))
    d = r.to_dfa()
    for length in range(4):
        for word in product(sorted(r.symbols()), repeat=length):
            assert d.accepts(word) == r.accepts(word), word
    assert d.is_equivalent(r.to_nfa())
