"""Guided tour of automata_extensions.  Run:  python examples/demo.py"""
from automata_extensions.examples import course_automata
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import Grammar
from automata_extensions.regex import parse_regex


def title(text):
    print("\n=== " + text + " ===")


# A DFA over {a, b}: the number of a's is a multiple of 3.
d = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "2", "b": "1"},
                 "2": {"a": "0", "b": "2"}},
    initial_state="0", final_states={"0"})

title("Analysis")
print("accessible:", sorted(d.accessible_states()), "| trim?", d.is_trim())
print("BFS:", d.bfs(), "| DFS:", d.dfs())
print("SCC:", [sorted(c) for c in d.strongly_connected_components()])
print("empty?", d.is_empty(), "| finite?", d.is_finite())

title("Reading a word")
print(d.run("aaab"))
print(d.run("aab"))
print("trace:", d.execution_trace("aab"))

title("Regular expressions (three methods)")
print("state elimination :", d.to_regex())
print("Arden             :", d.to_regex_arden())
print("best of many      :", d.to_regex_optimum())
print(d.equation_system())
print("\n".join(d.equation_system().solve().steps[:4]), "...")

title("Minimisation")
messy = course_automata()["table_6_1_a"]
print("states before:", len(messy.states), "-> after:", len(messy.minimize().states))
print(messy.pair_table_str(show_round=True))
print("classes:", [sorted(c) for c in messy.equivalence_classes()])
print("Brzozowski gives the same size:", len(messy.brzozowski_minimize().states))

title("Brzozowski derivatives")
r = parse_regex("(a|b)*abb")
print("d/da =", r.derivative("a"), "| d/da d/db d/db =", r.derivative_word("abb"))
print("number of distinct derivatives:", len(r.all_derivatives()))
print("derivative DFA states:", sorted(r.to_dfa().states))

title("Epsilon-NFA -> DFA")
nfa = course_automata()["fig_8_1_a"]
print("epsilon closure of 0:", sorted(nfa.epsilon_closure("0")))
print("without epsilon:", len(nfa.remove_epsilon_transitions().states), "states;",
      "DFA:", len(nfa.determinize().states), "states; minimal:", len(nfa.minimize().states))

title("Languages as sets")
e = ExtendedDFA(states={"p", "q"}, input_symbols={"a", "b"},
                transitions={"p": {"a": "p", "b": "q"}, "q": {"a": "q", "b": "p"}},
                initial_state="p", final_states={"p"})
print("shortest word separating d and e:", repr(d.counterexample(e)))
print("d ∩ e included in d?", d.intersection(e).is_included_in(d))
print("syntactic monoid of d:", d.syntactic_monoid().words())

title("Grammars and derivation trees")
print(d.to_grammar())
tree = d.derivation_tree("aaa")
print(tree.sequence())
print(tree)
g = Grammar.from_string("S -> aSb | ε")
print("a^n b^n parse:", g.parse("aabb").to_bracket())
print("NFA from 'S -> aS | b' accepts aab:",
      ExtendedNFA.from_grammar_string("S -> aS | b").accepts("aab"))

title("Drawings")
print(d.dot().splitlines()[0], "...", len(d.tikz().splitlines()), "lines of TikZ")
