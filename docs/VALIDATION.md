# Vérification des 62 objectifs d’INF352

Cette table suit la numérotation du § 4.1 du sujet. Chaque lien renvoie au fichier
qui contient le test indiqué. Un même test peut vérifier plusieurs propriétés.
Les méthodes et leurs coûts figurent dans [Algorithmes](ALGORITHMES.md).

## Reproduire les contrôles

Depuis la racine du dépôt, après [installation](../README.md#installation),
exécuter la suite complète, puis au besoin un contrôle ciblé sur le complément.

```bash
python -m pytest -q -rs
python -m pytest -q tests/test_dfa_algorithms.py::test_complement_forgetting_completion_would_be_wrong
```

**Résultats de la validation sous Linux** — 960 cas réussis, aucun échec et
aucun test ignoré sur chacune des versions Python 3.10.22 et 3.12.14 avec
automata-lib 9.2.0. Graphviz et pdflatex étaient présents. Sans ces outils,
vérifier les tests ignorés au point 41.

La suite inclut les 939 cas précédents, les 12 cas de
[test_delegation.py](../tests/test_delegation.py), le doctest de la figure 3.1a,
les 7 cas de [test_token_words.py](../tests/test_token_words.py) et un contrôle du placement
de la boucle en cellule 38.
La commande par défaut collecte les tests du dossier tests et les
exemples de docstrings du paquet.

### Portée des tests

- Les cas sur les jetons vérifient que le symbole `go` reste distinct de la
  suite de lettres `g`, `o`. Ils couvrent les témoins, les résiduels, les
  classes, le monoïde et les dérivées. Deux conversions vérifient aussi les
  collisions entre terminaux et noms de non-terminaux.

- Les contrôles de délégation couvrent notamment les opérations mixtes,
  le puits vide, un DFA complet déclaré partiel, les symboles littéraux et les
  deux modes de suppression des transitions ε. Comparer à la méthode native
  vérifie l’adaptation des résultats. Les simulations sur mots bornés apportent
  un contrôle indépendant des méthodes natives.
- Les 41 automates du cours sont comparés à des objets reconstruits avec les
  classes natives DFA et NFA. L’égalité entre DFA porte sur tout le langage.
  Elle est vérifiée après émondage, déterminisation, suppression des ε,
  minimisation, construction résiduelle et conversion par grammaires.
- Les expressions produites par élimination et par Arden sont reconverties
  en NFA par Thompson, puis comparées au langage initial par la bibliothèque
  d’origine. La construction par dérivées est évaluée séparément sur 15
  expressions, avec énumération des mots de longueur au plus 6. Les grandes
  expressions, en particulier celles de la table 7.1a, peuvent rendre cette
  dernière construction très lente.
- Les autres contrôles combinent exemples à résultat connu, comparaisons
  avec un simulateur indépendant sur des mots bornés et vérifications de
  structure. Ces essais ne prouvent pas la correction pour toute entrée.
- Les six blocs Python du README s’exécutent chacun dans un espace de noms
  indépendant. Les tests de dessin vérifient les formats et la compilation,
  sans juger la lisibilité de tous les schémas possibles.

## Niveau 1

| N° | Objectif | Tests exécutés |
|---:|---|---|
| 1 | Parcours en profondeur (itératif et récursif) | [`test_bfs_dfs_tree_shape`](../tests/test_dfa_algorithms.py) |
| 2 | Parcours en largeur | [`test_bfs_dfs_tree_shape`](../tests/test_dfa_algorithms.py) |
| 3 | États accessibles | [`test_accessible_states`](../tests/test_dfa_algorithms.py) |
| 4 | Test d'accessibilité | [`test_is_accessible`](../tests/test_dfa_algorithms.py) |
| 5 | États coaccessibles | [`test_coaccessible_states`](../tests/test_dfa_algorithms.py) |
| 6 | Test de coaccessibilité | [`test_coaccessible_states`](../tests/test_dfa_algorithms.py) |
| 7 | États utiles | [`test_useful_and_trim`](../tests/test_dfa_algorithms.py) |
| 8 | Émondage | [`test_trim_preserves_the_language`](../tests/test_course_examples.py)<br>[`test_trim_empty_gnfa_keeps_endpoints_without_adding_a_path`](../tests/test_gnfa_and_utils.py)<br>[`test_restrict_nfa_with_implicit_empty_row`](../tests/test_nfa_algorithms.py) |
| 9 | Test émondé | [`test_useful_and_trim`](../tests/test_dfa_algorithms.py) |
| 10 | Composantes fortement connexes | [`test_strongly_connected_components_are_correct`](../tests/test_course_examples.py) |
| 11 | Existence d'un cycle | [`test_has_cycle`](../tests/test_dfa_algorithms.py) |
| 12 | Cycle à partir d'un état | [`test_has_cycle_from_ignores_unreachable_cycle`](../tests/test_dfa_algorithms.py) |
| 13 | Langage vide | [`test_emptiness_matches_brute_force`](../tests/test_course_examples.py) |
| 14 | Langage infini | [`test_finiteness_matches_the_pumping_criterion`](../tests/test_course_examples.py)<br>[`test_epsilon_cycle_does_not_make_the_language_infinite`](../tests/test_nfa_algorithms.py) |
| 15 | Reconnaissance d'un mot | [`test_accepts`](../tests/test_run_and_trace.py) |
| 16 | Trace d'exécution | [`test_states_trace_dfa_and_nfa`](../tests/test_run_and_trace.py)<br>[`test_run_object`](../tests/test_run_and_trace.py) |
| 17 | États atteignables depuis q | [`test_reachable_states`](../tests/test_dfa_algorithms.py) |
| 18 | Prédécesseurs / successeurs | [`test_predecessors_successors_graph`](../tests/test_dfa_algorithms.py) |
| 19 | Sous-automate induit | [`test_induced_subautomaton`](../tests/test_dfa_algorithms.py)<br>[`test_restrict_nfa_with_implicit_empty_row`](../tests/test_nfa_algorithms.py) |
| 20 | Test complet | [`test_is_complete_and_complete`](../tests/test_dfa_algorithms.py) |
| 21 | Complétion | [`test_complete_custom_trap`](../tests/test_dfa_algorithms.py)<br>[`test_is_complete_and_complete`](../tests/test_dfa_algorithms.py) |
| 22 | Complément | [`test_complement_forgetting_completion_would_be_wrong`](../tests/test_dfa_algorithms.py)<br>[`test_complement_flips_the_language`](../tests/test_course_examples.py) |
| 23 | Produit cartésien | [`test_product_is_lazy`](../tests/test_dfa_algorithms.py) |
| 24 | Inclusion L1 ⊆ L2 | [`test_inclusion_and_equivalence`](../tests/test_relations.py) |
| 25 | Égalité de langages | [`test_equivalence_between_dfa_and_nfa`](../tests/test_relations.py)<br>[`test_counterexample`](../tests/test_relations.py) |
| 26 | Isomorphisme | [`test_isomorphism_handles_unreachable_states`](../tests/test_relations.py)<br>[`test_every_course_automaton_is_isomorphic_to_its_renaming`](../tests/test_relations.py) |
| 27 | Préfixe-clos | [`test_prefix_closed`](../tests/test_dfa_algorithms.py) |
| 28 | Plus grand sous-langage préfixe-clos | [`test_prefix_closure_matches_brute_force`](../tests/test_course_examples.py)<br>[`test_prefix_closed_sublanguage_initial_not_final`](../tests/test_dfa_algorithms.py) |
| 29 | États distinguables | [`test_distinguishable_states_and_rounds`](../tests/test_minimization.py) |
| 30 | Classes de Myhill–Nerode | [`test_equivalence_classes_on_redundant_dfa`](../tests/test_minimization.py) |
| 31 | Test minimal | [`test_is_minimal_requires_complete`](../tests/test_minimization.py)<br>[`test_minimize_on_course_dfas`](../tests/test_minimization.py) |
| 32 | Minimisation | [`test_minimize_merges_and_drops_unreachable`](../tests/test_minimization.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 33 | Test déterministe | [`test_is_deterministic`](../tests/test_nfa_algorithms.py) |
| 34 | ε-fermeture | [`test_epsilon_closure`](../tests/test_nfa_algorithms.py)<br>[`test_epsilon_closure_transitive`](../tests/test_nfa_algorithms.py) |
| 35 | Déterminisation | [`test_determinize_builds_only_reachable_subsets`](../tests/test_nfa_algorithms.py) |
| 36 | Renversement | [`test_reverse_nfa_and_dfa`](../tests/test_nfa_algorithms.py)<br>[`test_reverse_without_final_state_is_empty`](../tests/test_nfa_algorithms.py) |
| 37 | Suppression des ε-transitions | [`test_remove_epsilon_transitions`](../tests/test_nfa_algorithms.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 38 | Langage universel | [`test_is_universal`](../tests/test_dfa_algorithms.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 39 | Élimination d'états d'un ε-AFEND normalisé | [`test_generalized_automaton_elimination`](../tests/test_gnfa_and_utils.py)<br>[`test_elimination_steps`](../tests/test_regex.py) |
| 40 | Export DOT | [`test_dot_structure`](../tests/test_mixins_visualisation.py)<br>[`test_dot_merges_parallel_edges_and_shows_epsilon`](../tests/test_mixins_visualisation.py) |
| 41 | Export SVG / PDF / TikZ | [`test_graphviz_outputs`](../tests/test_mixins_visualisation.py)<br>[`test_builtin_svg_is_valid_xml`](../tests/test_mixins_visualisation.py)<br>[`test_generated_latex_really_compiles`](../tests/test_mixins_visualisation.py) |

## Niveau 2

| N° | Objectif | Tests exécutés |
|---:|---|---|
| 42 | Union | [`test_union_of_nfa_keeps_states_apart`](../tests/test_nfa_algorithms.py)<br>[`test_product_and_set_operations`](../tests/test_dfa_algorithms.py) |
| 43 | Intersection | [`test_product_and_set_operations`](../tests/test_dfa_algorithms.py) |
| 44 | Différence | [`test_product_and_set_operations`](../tests/test_dfa_algorithms.py) |
| 45 | Concaténation | [`test_union_concatenation_star`](../tests/test_nfa_algorithms.py) |
| 46 | Étoile | [`test_union_concatenation_star`](../tests/test_nfa_algorithms.py)<br>[`test_kleene_star_of_empty_language`](../tests/test_nfa_algorithms.py) |
| 47 | Quotient à gauche | [`test_left_quotient_dfa_nfa`](../tests/test_quotients_morphisms.py) |
| 48 | Quotient à droite | [`test_right_quotient_direct_and_by_duality`](../tests/test_quotients_morphisms.py) |
| 49 | Dérivées de Brzozowski | [`test_derivatives_by_hand`](../tests/test_regex.py)<br>[`test_regex_three_way_agreement`](../tests/test_regex.py) |
| 50 | Automate de Brzozowski | [`test_reference_conversions`](../tests/test_reference.py) |
| 51 | Regex → NFA | [`test_thompson_from_regex`](../tests/test_nfa_algorithms.py)<br>[`test_thompson_state_count_is_linear`](../tests/test_nfa_algorithms.py) |
| 52 | NFA → DFA | [`test_determinize`](../tests/test_nfa_algorithms.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 53 | DFA → regex par élimination | [`test_to_regex_all_methods_preserve_language`](../tests/test_regex.py)<br>[`test_reference_regex`](../tests/test_reference.py) |
| 54 | DFA → regex par Arden | [`test_equation_system`](../tests/test_regex.py)<br>[`test_reference_regex`](../tests/test_reference.py) |

## Niveau 3

| N° | Objectif | Tests exécutés |
|---:|---|---|
| 55 | Automate ↔ grammaire régulière | [`test_automaton_grammar_round_trips`](../tests/test_grammar.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 56 | Arbres de dérivation | [`test_derivation_tree_sequence_matches_the_documentation`](../tests/test_grammar.py)<br>[`test_leftmost_and_rightmost_differ`](../tests/test_grammar.py) |
| 57 | Lemme d'Arden | [`test_arden_lemma`](../tests/test_regex.py) |
| 58 | Systèmes d'équations rationnelles | [`test_equation_system`](../tests/test_regex.py) |
| 59 | Classes de Myhill–Nerode | [`test_myhill_nerode_classes`](../tests/test_minimization.py) |
| 60 | Automate résiduel | [`test_residual_of_each_state_is_a_left_quotient`](../tests/test_minimization.py)<br>[`test_reference_conversions`](../tests/test_reference.py) |
| 61 | Morphismes | [`test_is_morphism_to`](../tests/test_quotients_morphisms.py)<br>[`test_quotient_by_merges_states`](../tests/test_quotients_morphisms.py)<br>[`test_project`](../tests/test_quotients_morphisms.py) |
| 62 | Monoïde syntaxique | [`test_syntactic_monoid_counter`](../tests/test_minimization.py)<br>[`test_syntactic_monoid_uses_the_minimal_automaton`](../tests/test_minimization.py) |
