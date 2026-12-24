"""Language checks using only the upstream library for the comparison.

Rebuild plain automata to avoid dispatching to any overridden methods.
DFA equality checks the whole language, including words longer than the
bounds used by the independent enumerative tests in test_course_examples.
"""
import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.examples import course_automata


COURSE = course_automata()


def reference_dfa(machine):
    if isinstance(machine, DFA):
        return DFA(**machine.input_parameters)
    return DFA.from_nfa(NFA(**machine.input_parameters), minify=False)


@pytest.mark.parametrize("name", sorted(COURSE))
def test_reference_conversions(name):
    machine = COURSE[name]
    expected = reference_dfa(machine)
    minimum = expected.to_complete().minify()
    assert machine.is_empty() == expected.isempty()
    assert machine.is_finite() == expected.isfinite()
    complement = expected.complement()
    assert machine.is_universal() == complement.isempty()
    assert reference_dfa(machine.complement()) == complement
    assert reference_dfa(machine.trim()) == expected
    assert reference_dfa(machine.to_dfa()) == expected
    assert reference_dfa(machine.remove_epsilon_transitions()) == expected
    for result in (machine.minimize(), machine.brzozowski_minimize(), machine.residual_automaton()):
        assert reference_dfa(result) == expected
        assert len(result.states) == len(minimum.states)
    for grammar in (machine.to_grammar(), machine.to_left_grammar()):
        assert reference_dfa(grammar.to_nfa()) == expected


@pytest.mark.parametrize("name", sorted(COURSE))
def test_reference_regex(name):
    machine = COURSE[name]
    expected = reference_dfa(machine)
    for regex in (machine.to_regex(), machine.to_regex_arden()):
        assert reference_dfa(regex.to_nfa(machine.input_symbols)) == expected
