import pytest

import oracle
from automata_extensions.equations import EquationSystem, arden
from automata_extensions.examples import course_automata
from automata_extensions.regex import (EMPTY, EPS, RegexSyntaxError, concat, parse_regex, star,
                                       union)

SAMPLES = ["a", "ab", "a|b", "a*", "(a|b)*a", "(ab)*", "a?b", "a+", "(a|b)*abb", "()", "a|()",
           "(a*b*)*", "b*(ab*ab*a)*", "((a|b)(a|b))*", "a(a|b)*b|b"]


def test_parser_precedence_and_printing():
    assert str(parse_regex("ab|c*")) == "ab|c*"
    assert str(parse_regex("(a|b)c")) == "(a|b)c"
    assert str(parse_regex("a?")) == "a?"
    assert str(parse_regex("()")) == "()"
    assert str(parse_regex("a**")) == "a*"
    assert parse_regex("a|b") == parse_regex("b|a|b")             # ACI normal form
    assert parse_regex("a+") == parse_regex("aa*")


@pytest.mark.parametrize("bad", ["(a", "a)", "*a", "a|*", "\\"])
def test_parser_errors(bad):
    with pytest.raises(RegexSyntaxError):
        parse_regex(bad)


def test_print_parse_roundtrip():
    for text in SAMPLES:
        r = parse_regex(text)
        assert parse_regex(str(r)) == r


def test_smart_constructors_identities():
    a = parse_regex("a")
    assert union(a, EMPTY) == a and concat(a, EPS) == a and concat(a, EMPTY) == EMPTY
    assert star(EMPTY) == EPS and star(EPS) == EPS and star(star(a)) == star(a)
    assert star(union(EPS, a)) == star(a)
    assert union(EPS, star(a)) == star(a)


def test_nullable():
    assert parse_regex("a*").nullable() and parse_regex("a?b*").nullable()
    assert not parse_regex("a?b").nullable()
    assert parse_regex("()").nullable() and not parse_regex("a").nullable()
    assert not EMPTY.nullable()


def test_derivatives_by_hand():
    r = parse_regex("(a|b)*abb")
    assert str(parse_regex("ab").derivative("a")) == "b"
    assert parse_regex("a*").derivative("a") == parse_regex("a*")
    assert parse_regex("a").derivative("b") == EMPTY
    assert r.derivative("a").derivative("b").derivative("b").nullable()
    assert parse_regex("a?b").derivative("a") == parse_regex("b")


@pytest.mark.parametrize("text", SAMPLES)
def test_regex_three_way_agreement(text):
    r = parse_regex(text)
    alphabet = {"a", "b"}
    expected = oracle.regex_language(r, alphabet, 6)
    assert frozenset(w for w in oracle.words(alphabet, 6) if r.accepts(w)) == expected
    assert oracle.language(r.to_dfa(alphabet), 6) == expected
    assert oracle.language(r.to_nfa(alphabet), 6) == expected


def test_finite_number_of_derivatives():
    r = parse_regex("(a|b)*abb")
    ds = r.all_derivatives()
    assert len(ds) == 4 and r.to_dfa().minimize().states.__len__() == 4


def test_brzozowski_dfa_is_minimal_for_simple_cases():
    assert len(parse_regex("(a|b)*abb").to_dfa().states) == 4
    assert parse_regex("(a|b)*").to_dfa().is_universal()


def test_empty_regex():
    assert EMPTY.to_dfa({"a"}).is_empty()
    assert str(EMPTY) == "∅" and not EMPTY.accepts("a")


def test_simplify_is_idempotent():
    for text in SAMPLES:
        r = parse_regex(text)
        assert r.simplify().simplify() == r.simplify()


def _small_course_automata():
    return {k: v for k, v in course_automata().items() if len(v.states) <= 6}


@pytest.mark.parametrize("name", sorted(_small_course_automata()))
def test_to_regex_all_methods_preserve_language(name):
    fa = course_automata()[name]
    ref = oracle.language(fa, 5)
    for regex in (fa.to_regex(), fa.to_regex_arden()):
        assert oracle.regex_language(regex, fa.input_symbols, 5) == ref


@pytest.mark.parametrize("name", ["fig_3_1_a", "fig_3_1_d", "fig_7_1_a", "fig_8_1_a", "fig_73_b"])
def test_to_regex_optimum_is_not_worse_and_correct(name):
    fa = course_automata()[name]
    best, plain = fa.to_regex_optimum(), fa.to_regex()
    assert best.size() <= plain.size()
    assert oracle.regex_language(best, fa.input_symbols, 5) == oracle.language(fa, 5)
    best_a, plain_a = fa.to_regex_arden_optimum(), fa.to_regex_arden()
    assert best_a.size() <= plain_a.size()
    assert oracle.regex_language(best_a, fa.input_symbols, 5) == oracle.language(fa, 5)


def test_to_regex_empty_and_epsilon(empty_dfa):
    assert empty_dfa.to_regex() == EMPTY and empty_dfa.to_regex_arden() == EMPTY
    only_eps = course_automata()["fig_4_1_b"]            # b*
    assert str(only_eps.to_regex()) == "b*"


def test_to_regex_order_changes_text_not_language(d):
    r1, r2 = d.to_regex(order=["0", "1", "2"]), d.to_regex(order=["2", "1", "0"])
    assert oracle.regex_language(r1, "ab", 6) == oracle.regex_language(r2, "ab", 6)
    with pytest.raises(ValueError):
        d.to_regex(order=["0", "1"])


def test_elimination_steps(d):
    steps = d.elimination_steps()
    assert len(steps) == len(d.states) + 1
    assert steps[0].internal_states() == ["0", "1", "2"] and steps[-1].internal_states() == []
    with pytest.raises(ValueError):
        steps[0].regex()


def test_arden_lemma():
    a, b = parse_regex("ab"), parse_regex("c")
    x = arden(a, b)
    assert str(x) == "(ab)*c"
    left = oracle.regex_language(x, "abc", 6)
    right = oracle.regex_language(union(concat(a, x), b), "abc", 6)
    assert left == right


def test_equation_system(d):
    system = d.equation_system()
    assert isinstance(system, EquationSystem)
    assert "X_0 = bX_0 | aX_1 | ()" == system.equation("0")
    solution = system.solve()
    assert any("Arden" in s for s in solution.steps)
    assert oracle.regex_language(solution.regex, "ab", 6) == oracle.language(d, 6)
    other = system.solve(order=["2", "1"])
    assert oracle.regex_language(other.regex, "ab", 6) == oracle.language(d, 6)
    with pytest.raises(ValueError):
        system.solve(order=["1"])


@pytest.mark.parametrize("char", [" ", "\t", "\n", "\u00a0", "\\", "|", "∅"])
def test_literal_roundtrip(char):
    from automata_extensions.regex import Symbol

    literal = Symbol(char)
    assert parse_regex(str(literal)) == literal
    assert parse_regex(" a \\" + char + " b ") == concat(Symbol("a"), literal, Symbol("b"))


def test_whitespace_after_escaped_backslash():
    assert parse_regex(r"a \\ b").accepts("a\\b")
    assert not parse_regex(r"a \ b").accepts("ab")
    assert parse_regex(r"a \ b").accepts("a b")


def test_derivative_constructions_require_the_full_alphabet():
    r = parse_regex("a|b")
    for build in (r.all_derivatives, r.to_dfa, r.to_nfa):
        with pytest.raises(ValueError):
            build(input_symbols={"a"})
    assert r.to_dfa(input_symbols=iter("abc")).accepts("b")
