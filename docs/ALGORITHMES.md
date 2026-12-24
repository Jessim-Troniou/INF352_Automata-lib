# Algorithmes implémentés — correspondance avec le cahier des charges

Notations : `Q` états, `E` transitions, `Σ` alphabet, `n = |Q|`, `m = |E|`, `k = |Σ|`.
Les transformations préservent l'automate initial (`dfa2 = dfa.trim()`), renvoient des objets
de la bibliothèque (`ExtendedDFA`, `ExtendedNFA`, `Regex`, `Grammar`…) et sont composables :
`dfa.trim().minimize().to_regex()`.

Les algorithmes « de graphe » sont écrits **une seule fois** au niveau `ExtendedFA` (trois crochets
`_edges`, `_initial`, `_finals` suffisent) : ils fonctionnent donc sur `ExtendedDFA`, `ExtendedNFA`
et `ExtendedGNFA`.

[Tests de chaque objectif](VALIDATION.md)

Les coûts de parcours supposent des listes d’adjacence déjà ordonnées.
Pour rendre les sorties reproductibles, l’implémentation trie les états et les
voisins. Cette préparation ajoute au plus O(n log n + m log m) comparaisons
pour des clés de taille constante. Les coûts des opérations sur DFA supposent
des entrées déterministes. Pour un NFA, ajouter la déterminisation si la méthode
la délègue. On note r le nombre de sous-ensembles atteints, au plus 2ⁿ.

Pour les points 39, 53, 54 et 58, les bornes cubiques comptent les opérations
sur les expressions. Matérialiser les expressions peut coûter un temps et un
espace exponentiels. Pour le point 57, Arden donne la plus petite solution
et garantit l’unicité lorsque le coefficient ne contient pas ε.

Les [adaptations à la bibliothèque](../README.md#architecture) conservent
l’alphabet et le type étendu. Les coûts des opérations de produit supposent des
DFA déjà complets, hors minimisation facultative. Pour la déterminisation,
la bibliothèque calcule les fermetures ε de tous les états puis réunit les
fermetures des cibles. Une borne prudente est D = O(n(n+m) + r(nm + kn)),
avec des opérations de hachage élémentaires à coût constant. Les coûts de
tri et de représentation des étiquettes peuvent s’y ajouter.

Pour les points 25, 29, 59, 60 et 62, les mots renvoyés sont des chaînes sur
les alphabets de lettres simples et des tuples de symboles dès que l’alphabet
contient un jeton long. Cela distingue le jeton `go` de la suite `g`, `o`.
Les coûts des parcours excluent la copie des mots sauf mention contraire.

## Niveau 1

| # | Point du sujet | Méthode | Principe | Complexité |
|---|---|---|---|---|
| 1 | Parcours en profondeur (itératif et récursif) | `dfs(start, recursive)` | pile explicite / récursion, voisins triés | O(n+m) |
| 2 | Parcours en largeur | `bfs(start)` | file, exploration par niveaux | O(n+m) |
| 3 | États accessibles | `accessible_states()` | BFS depuis l'état initial | O(n+m) |
| 4 | Test d'accessibilité | `is_accessible(q)` | appartenance à l'ensemble précédent | O(n+m) |
| 5 | États coaccessibles | `coaccessible_states()` | BFS sur le graphe **renversé** depuis les finals | O(n+m) |
| 6 | Test de coaccessibilité | `is_coaccessible(q)` | appartenance | O(n+m) |
| 7 | États utiles | `useful_states()` | accessibles ∩ coaccessibles | O(n+m) |
| 8 | Émondage | `trim()` | restriction aux états utiles (pour ∅, garde l’initial et aussi le final obligatoire d’un GNFA) | O(n+m) |
| 9 | Test émondé | `is_trim()` | tous les états sont utiles | O(n+m) |
| 10 | Composantes fortement connexes | `strongly_connected_components()`, `is_strongly_connected()` | Tarjan itératif (index / low-link) | O(n+m) |
| 11 | Existence d'un cycle | `has_cycle()` | DFS 3 couleurs : arête vers un sommet « gris » | O(n+m) |
| 12 | Cycle à partir d'un état | `has_cycle_from(q)` | même DFS restreint au sous-graphe accessible depuis q | O(n+m) |
| 13 | Langage vide | `is_empty()` | aucun état accessible n'est final | O(n+m) |
| 14 | Langage infini | `is_finite()` | cycle utile contenant une arête **non-ε** (SCC du sous-graphe utile) | O(n+m) |
| 15 | Reconnaissance d'un mot | `accepts(w)` | lecture native des chaînes, trace étendue pour les suites de symboles | O(\|w\|(n+m)) |
| 16 | Trace d'exécution | `run(w)`, `states_trace(w)`, `execution_trace(w)` | suite des configurations (états ou ensembles d'états), `Run.path()` → `q0 → q1 → accept` | O(\|w\|(n+m)) |
| 17 | États atteignables depuis q | `reachable_states(q)` | BFS depuis q | O(n+m) |
| 18 | Prédécesseurs / successeurs | `predecessors_graph(q)`, `successors_graph(q)` | parcours (inverse) des transitions | O(n+m) |
| 19 | Sous-automate induit | `induced_subautomaton(S)` | restriction des transitions à S | O(n+m) |
| 20 | Test complet | `is_complete()` | chaque état a une transition par lettre | O(nk) |
| 21 | Complétion | `complete(trap_state)` | ajout d'un puits `sink` | O(nk) |
| 22 | Complément | `complement(minify)` | compléter **puis** échanger finals / non-finals | O(nk) (NFA avec déterminisation préalable) |
| 23 | Produit cartésien | `product(other, is_final)` | construction paresseuse : seuls les couples accessibles | O(n₁n₂k) |
| 24 | Inclusion L1 ⊆ L2 | `is_included_in(other)` | L1 ∩ complément(L2) est vide | O(n₁n₂k) |
| 25 | Égalité de langages | `is_equivalent(other)`, `counterexample(other)` | double inclusion ; BFS du produit pour le plus court mot séparant | O(n₁n₂k) |
| 26 | Isomorphisme | `isomorphism_to(other)`, `is_isomorphic_to(other)` | appariement en ordre BFS + retour arrière (appariement forcé sur la partie accessible d’un DFA) | recherche potentiellement factorielle sur NFA ou états inaccessibles |
| 27 | Préfixe-clos | `is_prefix_closed()` | tous les états utiles sont finals | O(n+m) |
| 28 | Plus grand sous-langage préfixe-clos | `prefix_closed_sublanguage()` | on ne garde que les états finals et leurs transitions | O(n+m) |
| 29 | États distinguables | `distinguishable_states()`, `pair_table()`, `pair_table_str()`, `distinguishing_word(p,q)` | remplissage de table par tours synchrones (le tour = longueur du plus court mot séparant) | O(n³k) |
| 30 | Classes de Myhill–Nerode | `equivalence_classes()` | classes de paires non marquées | O(n³k) |
| 31 | Test minimal | `is_minimal()` | complet, accessible, classes singletons | O(n³k) |
| 32 | Minimisation | `minimize(keep_original_names)` | complétion puis raffinement natif des partitions | O(nk log(n+1)) pour le raffinement |
| 33 | Test déterministe | `is_deterministic()` | aucune ε-transition, ≤ 1 cible par (état, lettre) | O(n+m) |
| 34 | ε-fermeture | `epsilon_closure(q)`, `epsilon_closure_of_set(S)` | parcours des seules ε-transitions | O(n+m) |
| 35 | Déterminisation | `determinize()` / `to_dfa()` | sous-ensembles accessibles, départ = ε-fermeture de l'initial | D |
| 36 | Renversement | `reverse()` | NFA.reverse inverse les arcs et relie un nouveau départ aux anciens états finaux par ε | O(n+m) |
| 37 | Suppression des ε-transitions | `remove_epsilon_transitions()` | propagation via les ε-fermetures, sans retirer les états | O(n(n+m)) |
| 38 | Langage universel | `is_universal()` | complément, puis test du vide | O(nk) DFA |
| 39 | Élimination d'états d'un ε-AFEND normalisé | `to_generalized()`, `GeneralizedAutomaton.eliminate(q)`, `elimination_steps()` | un seul état initial sans arc entrant et un seul final sans arc sortant ; `p→q→r` devient `p -r1·r2*·r3→ r` | O(n³) |
| 40 | Export DOT | `dot()` | texte pur, arêtes parallèles fusionnées | O(n+m) |
| 41 | Export SVG / PDF / TikZ | `svg()`, `png()`, `pdf()`, `tikz()`, `latex()`, `animate(w)` | PNG et PDF via Graphviz, SVG aussi disponible en Python ; TikZ en Python pur ; animation HTML autonome | O(n+m) + mise en page |

## Niveau 2

| # | Point du sujet | Méthode | Principe | Complexité |
|---|---|---|---|---|
| 42 | Union | `union(other)` | DFA.union par produit, NFA.union par un nouveau départ et deux arcs ε | O(n₁n₂k) / O(n₁+n₂+m₁+m₂) |
| 43 | Intersection | `intersection(other)` | DFA.intersection accepte les couples de deux états finaux | O(n₁n₂k) |
| 44 | Différence | `difference(other)` | DFA.difference accepte les couples dont seul le premier état est final | O(n₁n₂k) |
| 45 | Concaténation | `concatenation(other)` | ε-arcs des finals de A vers l'initial de B | O(n₁+n₂+m₁+m₂) |
| 46 | Étoile | `kleene_star()` | nouvel état initial et final, ε-arcs de bouclage | O(n+m) |
| 47 | Quotient à gauche | `left_quotient_word(w)` | on lit w, on repart de l'état atteint | O(\|w\|+n+m) |
| 48 | Quotient à droite | `right_quotient_word(w)` | DFA : finals' = {q : δ(q,w) ∈ F} ; général : dualité par `reverse()` | O(n·\|w\|) |
| 49 | Dérivées de Brzozowski | `Regex.derivative(a)`, `derivative_word(w)`, `nullable()`, `all_derivatives()`, `to_dfa()` | AST + constructeurs intelligents (ACI) → ensemble fini de dérivées | dépend de la taille des dérivées et du tri des alternatives |
| 50 | Automate de Brzozowski | `brzozowski_minimize()` | det(rev(det(rev(A)))), sans état auxiliaire | O(2ⁿ) pire cas |
| 51 | Regex → NFA | `ExtendedNFA.from_regex(r)`, `Regex.to_nfa()` | Thompson | O(\|r\|) |
| 52 | NFA → DFA | `determinize()` | sous-ensembles | D |
| 53 | DFA → regex par élimination | `to_regex(order)`, `to_regex_optimum()` | GNFA natif ou ordre explicite sur les arbres de regex, puis comparaison des ordres | O(n³) / O(ordres·n³) |
| 54 | DFA → regex par Arden | `to_regex_arden(order)`, `to_regex_arden_optimum()` | système d’équations résolu par élimination de Gauss + lemme d’Arden | O(n³) par ordre, O(t·n³) pour t ordres essayés |

## Niveau 3

| # | Point du sujet | Méthode | Principe | Complexité |
|---|---|---|---|---|
| 55 | Automate ↔ grammaire régulière | `to_grammar()`, `to_left_grammar()`, `Grammar.to_nfa()`, `ExtendedNFA.from_grammar_string("S -> aS \| b")` | états = non-terminaux, arc = règle ; gauche-linéaire traité par miroir | O(n+m) |
| 56 | Arbres de dérivation | `Grammar.parse(w)` → `ParseTree` ; `derivation_tree(w)` ; `leftmost_derivation()`, `rightmost_derivation()`, `to_dot()`, `to_svg()`, `draw()` | table de dérivation ascendante (ε-règles, règles unité et récursivité gauche gérées) | polynomial en \|w\| |
| 57 | Lemme d'Arden | `equations.arden(A, B)` | solution minimale de X = A·X ∪ B donnée par A\*·B | O(\|A\|+\|B\|) |
| 58 | Systèmes d'équations rationnelles | `equation_system()`, `EquationSystem.solve(order)` → `ArdenSolution(regex, steps)` | une équation par état, élimination avec journal des étapes | O(n³) |
| 59 | Classes de Myhill–Nerode | `myhill_nerode_classes()` | mot le plus court menant à chaque classe | O(n³k) |
| 60 | Automate résiduel | `residual_automaton()`, `residual_words()` | états = quotients u⁻¹L après minimisation, mots en ordre longueur-lexicographique | raffinement O(nk log(n+1)), puis BFS et O(n²) au plus pour la copie des préfixes |
| 61 | Morphismes | `is_morphism_to(other, map, strict)`, `quotient_by(map)`, `project(letter_map)`, `relabel(map)`, `renamed()` | vérification arc par arc ; fusion d'états ; renommage de lettres | O(n+m) |
| 62 | Monoïde syntaxique | `syntactic_monoid()` → `SyntacticMonoid` (`len`, `words()`, `multiply`, `table()`, `idempotents()`, `is_aperiodic()`) | monoïde de transitions de l'automate **minimal**, engendré par BFS | raffinement O(nk log(n+1)), puis O(\|M\|·k·n) pour composer les transformations, hors copies des mots |
