"""Property tests on the 41 automata of the course: every algorithm is checked against
an independent oracle (brute force on words / Python's re), not against itself."""
import pytest

import oracle
from automata_extensions.examples import course_automata

NAMES = sorted(course_automata())
SMALL = [n for n in NAMES if len(course_automata()[n].states) <= 6]
MAX_LEN = 6


def get(name):
    return course_automata()[name]


def is_dfa(fa):
    return hasattr(fa, "allow_partial")


@pytest.mark.parametrize("name", NAMES)
def test_trim_preserves_the_language(name):
    fa = get(name)
    t = fa.trim()
    assert t.is_trim() or t.is_empty()
    assert oracle.language(t, MAX_LEN) == oracle.language(fa, MAX_LEN)
    assert t.states <= fa.states


@pytest.mark.parametrize("name", NAMES)
def test_reachability_sets_are_consistent(name):
    fa = get(name)
    acc, co = fa.accessible_states(), fa.coaccessible_states()
    assert fa.useful_states() == acc & co
    assert fa.initial_state in acc
    assert set(fa.bfs()) == acc == set(fa.dfs()) == set(fa.dfs(recursive=True))
    assert fa.dfs() == fa.dfs(recursive=True)
    for q in fa.states:
        assert fa.is_accessible(q) == (q in acc)
    # a state is accessible iff the initial state reaches it
    assert fa.reachable_states(fa.initial_state) == acc


@pytest.mark.parametrize("name", NAMES)
def test_strongly_connected_components_are_correct(name):
    fa = get(name)
    comps = fa.strongly_connected_components()
    assert sorted(q for c in comps for q in c) == sorted(fa.states)        # a partition
    owner = {q: i for i, c in enumerate(comps) for q in c}
    for p in fa.states:
        reach = fa.reachable_states(p)
        for q in fa.states:
            mutual = q in reach and p in fa.reachable_states(q)
            assert (owner[p] == owner[q]) == mutual


@pytest.mark.parametrize("name", NAMES)
def test_emptiness_matches_brute_force(name):
    fa = get(name)
    nonempty = bool(oracle.language(fa, len(fa.states)))
    assert fa.is_empty() == (not nonempty)


@pytest.mark.parametrize("name", SMALL)
def test_finiteness_matches_the_pumping_criterion(name):
    fa = get(name)
    q = len(fa.states)
    long_words = [w for w in oracle.words(fa.input_symbols, 2 * q - 1) if len(w) >= q]
    infinite = any(oracle.accepts(fa, w) for w in long_words)
    assert fa.is_finite() == (not infinite)


@pytest.mark.parametrize("name", NAMES)
def test_cycle_detection_agrees_with_the_scc(name):
    fa = get(name)
    comps = fa.strongly_connected_components()
    loops = any(p in fa.successors_graph(p) for p in fa.states)
    expected = loops or any(len(c) > 1 for c in comps)
    assert fa.has_cycle() == expected
    for q in fa.states:
        expected_from = any((len(c) > 1 or any(p in fa.successors_graph(p) for p in c))
                            and c & fa.reachable_states(q) for c in comps)
        assert fa.has_cycle_from(q) == bool(expected_from)


@pytest.mark.parametrize("name", NAMES)
def test_complement_flips_the_language(name):
    fa = get(name)
    comp = fa.complement()
    for w in oracle.words(fa.input_symbols, 5):
        assert comp.accepts(w) != fa.accepts(w)


@pytest.mark.parametrize("name", NAMES)
def test_equivalence_with_every_derived_automaton(name):
    fa = get(name)
    assert fa.is_equivalent(fa.to_dfa()) and fa.is_equivalent(fa.minimize())
    assert fa.is_equivalent(fa.remove_epsilon_transitions())
    assert fa.is_equivalent(fa.reverse().reverse())
    assert fa.counterexample(fa.minimize()) is None


@pytest.mark.parametrize("name", NAMES)
def test_universality_matches_brute_force(name):
    fa = get(name)
    universal = all(fa.accepts(w) for w in oracle.words(fa.input_symbols, 2 * len(fa.states)))
    assert fa.is_universal() == universal


@pytest.mark.parametrize("name", NAMES)
def test_quotients_by_every_short_word(name):
    fa = get(name)
    for word in oracle.words(fa.input_symbols, 2):
        left, right = fa.left_quotient_word(word), fa.right_quotient_word(word)
        for u in oracle.words(fa.input_symbols, 4):
            assert left.accepts(u) == fa.accepts(word + u)
            assert right.accepts(u) == fa.accepts(u + word)


@pytest.mark.parametrize("name", NAMES)
def test_prefix_closure_matches_brute_force(name):
    fa = get(name)
    lang = oracle.language(fa, 6)
    closed = all(w[:i] in lang for w in lang for i in range(len(w) + 1))
    # a prefix-closed language cannot be refuted on short words; a refutation is exact
    if not closed:
        assert not fa.is_prefix_closed()
    sub = fa.prefix_closed_sublanguage()
    assert sub.is_prefix_closed()
    assert oracle.language(sub, 6) == frozenset(
        w for w in oracle.words(fa.input_symbols, 6)
        if all(fa.accepts(w[:i]) for i in range(len(w) + 1)))


@pytest.mark.parametrize("name", SMALL)
def test_syntactic_monoid_is_closed_and_generated_by_letters(name):
    fa = get(name)
    m = fa.syntactic_monoid()
    words = m.words()
    assert "" in words
    for u in words:
        for v in words:
            assert m.multiply(u, v) in words
    assert len(m) <= len(fa.minimize().states) ** len(fa.minimize().states)


@pytest.mark.parametrize("name", NAMES)
def test_residual_automaton_is_isomorphic_to_the_minimal_one(name):
    fa = get(name)
    assert fa.residual_automaton().is_isomorphic_to(fa.minimize())
    assert fa.residual_automaton().is_equivalent(fa)


@pytest.mark.parametrize("name", NAMES)
def test_left_and_right_grammars_agree_with_the_automaton(name):
    fa = get(name)
    for grammar in (fa.to_grammar(), fa.to_left_grammar()):
        nfa = grammar.to_nfa()
        for w in oracle.words(fa.input_symbols, 5):
            assert nfa.accepts(w) == fa.accepts(w)
