"""Independent reference implementations used by the tests (they never call the mixins)."""
import itertools
import re


def words(alphabet, max_len):
    """All words over ``alphabet`` of length 0..max_len, shortest first."""
    letters = sorted(alphabet)
    for n in range(max_len + 1):
        for tup in itertools.product(letters, repeat=n):
            yield "".join(tup)


def _targets(fa, value):
    if hasattr(fa, "allow_partial"):          # DFA: the value is one state
        return {value}
    return {value} if isinstance(value, str) else set(value)


def accepts(fa, word):
    """Naive simulation on the raw transition table (handles ε as the '' key)."""
    def close(states):
        seen, stack = set(states), list(states)
        while stack:
            q = stack.pop()
            for p in _targets(fa, fa.transitions[q][""]) if "" in fa.transitions[q] else ():
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    current = close({fa.initial_state})
    for a in word:
        nxt = set()
        for q in current:
            if a in fa.transitions[q]:
                nxt |= _targets(fa, fa.transitions[q][a])
        current = close(nxt)
    return bool(current & set(fa.final_states))


def language(fa, max_len, alphabet=None):
    """Set of accepted words of length <= max_len."""
    alphabet = alphabet if alphabet is not None else fa.input_symbols
    return frozenset(w for w in words(alphabet, max_len) if accepts(fa, w))


def regex_language(regex, alphabet, max_len):
    """Language of a Regex object computed with Python's ``re`` as an independent oracle."""
    text = str(regex)
    if text == "∅":
        return frozenset()
    pattern = re.compile(text)
    return frozenset(w for w in words(alphabet, max_len) if pattern.fullmatch(w))
