# Compte rendu de l’extension automata-lib

## État vérifié le 24 décembre 2026

Ce bilan complète la synthèse initiale. Il inclut la révision des appels à
automata-lib après la validation du notebook. Les contrôles utilisent les
paquets officiels.

- L’installation locale fonctionne avec Python 3.10 et 3.12 et automata-lib 9.2.0.
  Les 960 cas pytest passent dans les deux environnements Linux avec Graphviz
  et pdflatex. Le [tableau des tests](docs/VALIDATION.md) relie chaque objectif
  aux tests correspondants et précise la portée des contrôles.
- Les validations ont notamment porté sur les alphabets, les automates partiels,
  l’émondage des NFA et GNFA et les espaces protégés dans les expressions.
- Le [manuel](docs/Documentation.pdf) présente 242 fiches. Chaque bloc a été
  extrait du PDF et exécuté séparément sous les deux versions de Python.
- Les 44 cellules de code de la [démonstration](notebooks/Demonstration.ipynb)
  ont été rejouées dans l’ordre. Le [conducteur](notebooks/Conducteur.md)
  détaille les manipulations et les résultats attendus.
- L’exemple de la figure 3.1a distingue désormais `aa` (accepté) de `aab`
  (refusé). Le doctest est inclus dans la commande de test habituelle.
  Les docstrings internes et les coûts des points 54 et 62 ont été précisés.

### Changements depuis la première validation

Les mots renvoyés par les méthodes de comparaison, de calcul des résiduels
et du monoïde gardent les limites des jetons. Les noms des dérivées et
des non-terminaux sont désambiguïsés en cas de collision. Les sept tests
supplémentaires utilisent des alphabets distincts de ceux du TD.

Le complément, les produits standard, la déterminisation et la minimisation
utilisent les méthodes de la bibliothèque d’origine. Le miroir, l’étoile,
l’union non déterministe, la concaténation et l’entrelacement passent par
les méthodes de NFA. Le [README](README.md#architecture) explique les variantes
de l’extension. Les opérations préservent les automates d’origine et peuvent
renvoyer le même objet si rien ne change.

La table des paires et les suffixes témoins expliquent les fusions du TD.
La cellule 13 compare les classes obtenues à celles du raffinement natif.
La cellule 14 contrôle le minimum par Brzozowski. La cellule 29 impose l’ordre
A, B, C pour illustrer l’effet de l’ordre d’élimination. La cellule 43 montre
également que l’arbre du langage vide contient une feuille et aucune lettre.

Le [README](README.md) et les [algorithmes](docs/ALGORITHMES.md) décrivent
l’interface actuelle, les limites et les coûts. Pour la suite, conserver les
comparaisons avec la bibliothèque d’origine et vérifier les nouveaux exemples
dans un environnement vierge.

---

## Archive de la synthèse initiale

Les sections 1 à 12 et la mémoire de travail qui suivent décrivent la situation
avant les validations. Les 840 tests et les réserves sur les paquets simulés
sont des données historiques. Pour reproduire la validation, utiliser les
instructions et les chiffres en tête de ce document.


Document autonome : un nouveau Claude (ou vous-même) doit pouvoir reprendre le projet sans la
conversation d'origine. Structure demandée par le §6 du sujet.

---

## 1. Contexte du projet

**Objectif initial.** Étendre `automata-lib` (version figée **9.2.0**) par héritage + mixins, sans
jamais modifier la bibliothèque, pour couvrir les 62 points du cahier des charges (niveaux 1 à 3 :
parcours, accessibilité, minimisation, opérations rationnelles, regex, dérivées de Brzozowski,
grammaires, arbres de dérivation, équations de langages, monoïde syntaxique…).

**Problème résolu.** `automata-lib` n'offre ni émondage, complétion/complément pédagogiques, SCC,
relations entre langages, contre-exemples, dérivées de regex, grammaires, arbres de dérivation,
équations d'Arden, monoïdes ; sa visualisation dépend de `pygraphviz`.

**Départ du projet.** Les sources d'une version précédente avaient été perdues : il ne restait que
la documentation « v1 » (API + exemples exécutés) et les automates d'exemple du cours. Tout le code
a donc été **réécrit** en reprenant l'API de la doc v1 et en comblant ses manques.

**Différences avec le paquet d'origine.** Voir §6. En résumé : le paquet d'origine n'est jamais
touché ; on ajoute des classes `ExtendedFA / ExtendedDFA / ExtendedNFA / ExtendedGNFA`.

**Vision d'architecture.** `ExtendedFA` contient tous les algorithmes qui ne dépendent que du graphe
(trois crochets `_edges`, `_initial`, `_finals`). `ExtendedDFA` et `ExtendedNFA` ajoutent leurs
mixins spécifiques. Les résultats sont toujours de **nouveaux** objets immuables.

## 2. État actuel

**Ce qui fonctionne** (tout est testé, 840 tests, voir §8 pour la réserve essentielle) : les 62 points
du sujet (tableau dans `docs/ALGORITHMES.md`).

**Ajouté** : paquet complet (53 modules), 41 automates du cours (`examples.py`), tests, README,
`docs/ALGORITHMES.md`, schémas (`docs/img`), exemple TikZ compilé, animation HTML, `pyproject.toml`.

**Modifié / supprimé** : rien dans `automata-lib`. Par rapport à la doc v1, on a supprimé le
monkey-patch de `cached_method` (non reproductible sans la lib) et le cache d'algorithmes.

**Fonctionnalités partielles**
* `ExtendedGNFA` : algorithmes de graphe, dessins, `to_regex` d'origine ; pas de conversion
  GNFA ↔ regex propre (les étiquettes sont des chaînes de regex non interprétées).
* Grammaires : seules les grammaires **régulières** se convertissent en automates ; les grammaires
  algébriques sont *analysées* (`parse`) mais sans transformations (CNF, suppression des ε/unités).
* Regex : syntaxe de base uniquement (`| * + ?`, `()`, `∅`, `\`).

## 3. Historique des décisions

| Problème | Options | Choix et raison | Compromis |
|---|---|---|---|
| Sources perdues | patcher la doc / réécrire | réécriture fidèle à la doc v1 (les exemples de la doc servent de recette) | quelques signatures changent (voir §6) |
| Où écrire les algorithmes ? | un par classe / mixins par domaine / crochets | **3 crochets** + mixins génériques : ~95 % du code est écrit une fois | un GNFA ne supporte pas les algorithmes qui lisent des lettres (`NotImplementedError`) |
| Cache des états accessibles ? | cache par objet / WeakKeyDictionary / aucun | **aucun** : objets immuables, pas de hash fiable (`DFA.__eq__` sémantique), BFS en O(n+m) | recalcul à chaque appel |
| Noms qui existent déjà dans la lib | tout surcharger / ne rien surcharger / surcharger en restant compatible | surcharge **uniquement** avec signature compatible (`complement`, `union`, `intersection`, `difference`, `kleene_star`, `reverse`, `eliminate_lambda`, `from_regex`) ; sinon nouveau nom (`left_quotient_word`, `concatenation`, `is_empty`…) | le comportement par défaut de `complement` diffère (`minify=False`) |
| Type de retour de `to_regex` | `str` / objet | objet `Regex` (AST) : `str()` donne le texte, `derivative`, `simplify`, `to_dfa` disponibles | la lib attend des `str` : utiliser `str(r)` |
| Simplification des regex | à la demande / à la construction | **constructeurs intelligents** (ACI, ∅, ε) : deux regex similaires sont égales, donc l'ensemble des dérivées est fini | pas de simplification algébrique plus poussée |
| Brzozowski | `reverse().to_dfa()` deux fois / construction directe | construction directe `reverse_determinize` : l'état initial auxiliaire de `reverse()` « fuit » dans les sous-ensembles et produit un automate correct **mais non minimal** (bug trouvé par les tests de propriétés) | `reverse()` garde l'état auxiliaire (nécessaire pour un NFA à un seul initial) |
| `trim` d'un langage vide | lever une erreur / garder l'initial | garder l'état initial seul | résultat non « utile » au sens strict |
| `minimize` d'un DFA partiel | rester partiel / compléter | renvoie le DFA **minimal complet** ; `is_minimal()` exige un DFA complet | un puits peut apparaître |
| `is_finite` avec ε | tout cycle / cycle utile avec lettre | cycle **utile contenant une arête non-ε** (SCC du sous-graphe utile) | — |
| Grammaires : tokenisation | toujours par caractère / toujours par espaces / mixte | par caractère *sauf* si une alternative contient un espace (alors tout par espaces) | `S -> if S \| go` demande des espaces partout |
| Visualisation | dépendre de pygraphviz / Graphviz en sous-processus / pur Python | `dot()` et `tikz()` en Python pur ; `png/pdf/svg` via le programme `dot` (variable `GRAPHVIZ_DOT`) ; `svg(engine="builtin")` et l'animation sans Graphviz | mise en page intégrée plus simple que celle de Graphviz |
| Tests | comparer au code lui-même / oracles | oracles **indépendants** (simulation brute, module `re`) + tests de mutation | — |

## 4. Modifications techniques détaillées

Tous les fichiers sont nouveaux. Les plus importants :

* `utils/common.py` — `EPSILON = ''`, `state_key` (ordre total déterministe, y compris frozensets),
  `sorted_states`, `state_label`, `fresh_state`, `target_set`, **fabriques** `make_dfa`, `make_nfa`,
  `nfa_from_edges`, `ensure_extended` (convertit un `DFA`/`NFA` simple).
* `utils/layout.py` — dessin SVG intégré (colonnes par distance BFS, boucles, arêtes courbes).
* `regex/ast.py`, `regex/parser.py` — AST immuable (`Empty, Epsilon, Symbol, Union, Concat, Star`),
  `union/concat/star/plus/optional`, `nullable`, `derivative`, `accepts`, `all_derivatives`, `to_dfa`,
  `to_nfa` ; parseur récursif descendant (`RegexSyntaxError`).
* `grammar/grammar.py`, `grammar/parse_tree.py` — `Grammar`, `Rule`, `ParseTree`, `Derivation` ;
  analyse ascendante à point fixe (ε-règles, règles unité, récursivité gauche).
* `equations.py` — `arden(A, B)`, `EquationSystem`, `ArdenSolution`.
* `fa/generalized.py` — `GeneralizedAutomaton` (ε-AFEND normalisé, `eliminate`).
* `fa/base.py` — `ExtendedFA`. `fa/dfa.py`, `nfa.py`, `gnfa.py` — crochets et `_restrict`.
* `fa/fa_mixins/` — `graph, accessibility, traversal, cycle, scc, subautomaton, word, determinism,
  epsilon, reverse, language_operations, relations, isomorphism, regex, regex_arden, regex_optimum,
  brzozowski, morphism, quotient_fa, grammar_fa, visualisation`.
* `fa/dfa_mixins/` — `completeness, complement, minimization, product, syntactic_monoid, residual,
  prefix, quotient_dfa`. `fa/nfa_mixins/` — `determinization, thompson, grammar_nfa, delegation`.
* Dépendance ajoutée : `automata-lib==9.2.0` uniquement (Graphviz, `graphviz`, `pytest` facultatifs).

## 5. Architecture actuelle

Flux : `ExtendedXXX` → crochets (`_edges`, `_initial`, `_finals`) → mixins génériques → résultats
fabriqués par `make_dfa` / `make_nfa` (toujours des `Extended*`). Les regex et grammaires sont des
objets séparés (`Regex`, `Grammar`) qui appellent les fabriques par import paresseux (évite les
cycles d'import `fa` ↔ `regex` ↔ `grammar`).

Ordre de résolution (MRO) : `ExtendedDFA → mixins DFA → ExtendedFA → mixins FA → DFA → FA → Automaton`.
Les mixins sont donc **avant** la classe de la lib : ce qu'ils définissent l'emporte.

**Points d'extension.** Ajouter un mixin dans `fa_mixins/` puis l'ajouter à `AnalyseMixin` ou
`ConversionMixin` (`fa_mixins/__init__.py`) ; pour un algorithme DFA-seulement, l'ajouter à la liste de
bases de `ExtendedDFA`. Un nouveau type d'automate n'a qu'à fournir les trois crochets.

## 6. Changements du fork

* Aucun fichier d'`automata-lib` modifié ; classes `Extended*` héritant de `FA/DFA/NFA/GNFA`.
* Méthodes qui **remplacent** celles de la lib (signatures compatibles) : `ExtendedDFA.complement /
  union / intersection / difference`, `ExtendedNFA.union / kleene_star / reverse / eliminate_lambda /
  from_regex`.
* Nouveautés : tout `docs/ALGORITHMES.md`. Par rapport à la doc v1 : dérivées/AST de regex, vrais arbres
  de dérivation, grammaires non régulières, `equation_system`, `elimination_steps`, `counterexample`,
  `distinguishing_word`, `shuffle`, `states_trace/run` pour NFA, `frozenset` partout.
* Changements d'API vs doc v1 : `to_regex*` renvoie un `Regex` ; `product(other, is_final)` reçoit deux
  booléens ; `quotient_by` renvoie un NFA ; `pair_table_str` aligne les colonnes ; DOT fusionne les arêtes
  parallèles et les états y sont nommés `s0, s1…` triés.

## 7. Choix techniques importants

* **Immuabilité** : aucune méthode ne modifie `self` (testé sur 24 méthodes × 4 automates). Quand il n'y a
  rien à faire, la méthode peut renvoyer `self` (`complete()` d'un DFA complet) — c'est sans danger.
* **Pas de `__slots__`** dans les mixins ni `Extended*` : `input_parameters` et `copy()` de la lib
  continuent de fonctionner, car `self.__slots__` retombe sur celui de `DFA`/`NFA`.
* **Ordre déterministe** partout (`state_key`), pour des sorties reproductibles.
* **Style** : docstrings numpydoc en anglais avec section `Complexity` ; lignes ≤ 100 caractères
  (`setup.cfg`) ; `typing` et `FrozenSet`.
* **Hypothèses** : états hashables ; lettres = chaînes ; ε = `''` ; les automates de la lib listent
  *tous* les états comme clés de `transitions` (toutes nos fabriques le font).

## 8. Bugs connus et limites

* **Réserve essentielle : le code n'a jamais été exécuté contre la vraie `automata-lib` 9.2.0 ni
  contre le vrai `pytest`** (pas de réseau là où il a été écrit). Tests lancés avec un mini-lanceur et une
  imitation minimale de l'API (constructeurs à arguments nommés, attributs figés, validation de base).
  → Première action : `pip install -e ".[dev]" && python -m pytest`.
* Risques à surveiller : validation stricte de `GNFA` ; noms privés (`_edges`, `_initial`, `_finals`,
  `_close`, `_restrict`, `_adjacency`…) qui masqueraient une méthode privée de la lib si les noms
  coïncidaient (jugé improbable) ; signature exacte de `NFA.from_regex` et `DFA.complement`.
* Limites algorithmiques : `isomorphism_to` exponentiel (NFA) ; remplissage de table en O(n³k) ; regex
  de sortie parfois très grandes ; le dessin intégré peut superposer des arêtes entre états non voisins
  d'une même colonne.
* Bug de `cached_method` de la lib (objet temporaire) : non corrigé ici ; contournement = nommer le résultat.
* Animation HTML : logique vérifiée avec Node contre un DOM simulé, **pas** dans un vrai navigateur.

## 9. TODO

**Critique** : exécuter la suite contre `automata-lib==9.2.0` et corriger les écarts ; vérifier
`ExtendedGNFA` sur la vraie validation.
**Importante** : transformations de grammaires algébriques (ε, unités, Chomsky, CYK) ; conversion
GNFA ↔ `Regex` propre ; `firstpos/followpos` et automate de Glushkov ; interface `Language` commune
(souhaitée dans le sujet) ; pytest en intégration continue.
**Amélioration** : variante Hopcroft O(nk log n) de la minimisation ; traces pour PDA ; génération
d'exercices ; doctests ; vérification `mypy` ; option de cache explicite.

## 10. Contexte implicite

* L'utilisateur est étudiant (projet pédagogique L2) : privilégier la lisibilité à la performance.
* Dans son fichier d'exemples, `'ϵ'`/`'eps'` sont des symboles ordinaires pour la lib ; `examples.py` les
  convertit en vraies ε (`''`). Les 41 automates ont été **vérifiés arête par arête** contre son fichier.
* Il utilise Windows + conda ; Graphviz s'y appelle par un chemin `…\Library\bin\dot.exe` : d'où
  `GRAPHVIZ_DOT` et l'appel en sous-processus (conflit de DLL avec `manim`/`pygraphviz`).
* Idées abandonnées : monkey-patch de `cached_method`, cache d'algorithmes, mixins par type d'automate.
* Pièges : oublier de compléter avant de complémenter ; comparer des alphabets différents (on lève
  `ValueError`) ; oublier les ε ; casser l'immutabilité.

## 11. Guide de reprise

1. `pip install -e ".[dev]" && python -m pytest` (voir §8).
2. Lire dans cet ordre : `utils/common.py` → `fa/fa_mixins/graph.py` → `fa/dfa.py` / `fa/nfa.py` →
   `accessibility.py`, `word.py` → `dfa_mixins/minimization.py` → `regex/ast.py` → `generalized.py` +
   `equations.py` → `grammar/grammar.py`.
3. Fichiers de test clés : `tests/oracle.py` (oracles), `tests/conftest.py`, `test_course_examples.py`.
4. Méthode de travail utilisée : écrire le test avec un oracle indépendant, puis le mixin ; relancer la
   suite ; injecter quelques bugs volontaires pour vérifier que les tests les voient.
5. Prochaine étape recommandée : TODO critique, puis grammaires algébriques.

## 12. Glossaire

* **Crochet** : `_edges/_initial/_finals`, vue « graphe » d'un automate.
* **Mixin** : classe sans état ni `__init__` qui apporte des méthodes.
* **Automate généralisé normalisé** : un initial sans arc entrant, un final sans arc sortant, arcs étiquetés par regex.
* **Dérivée de Brzozowski** : `a⁻¹L = {u : au ∈ L}` ; **ACI** : associativité, commutativité, idempotence de `|`.
* **Résiduel / classe de Nerode** : `u⁻¹L` / ensemble des mots ayant le même résiduel.
* **Monoïde syntaxique** : transformations des états de l'automate minimal engendrées par les lettres.
* **Puits (`sink`)** : état non final ajouté par `complete()`.

---

## Mémoire de travail

* Environnement de rédaction : Python 3.12, Graphviz et `pdflatex` présents, ni réseau ni pytest ni
  automata-lib. Outils jetables (non livrés) : imitation de l'API de la lib, mini-`pytest`, script de mutation
  (24 mutants, tous tués), mini-rasteriseur SVG, harnais Node pour l'animation.
* Résultat du dernier run : **840 passés, 0 échec**. Mutation : 24/24 tués après ajout des tests d'ε-cycle.
* Bugs trouvés *par les tests* : fuite de l'état auxiliaire dans Brzozowski ; tokenisation des grammaires
  à terminaux de plusieurs lettres ; absence de test d'ε-cycle (mutant survivant) ; option TikZ `stealth'`
  obsolète (trouvée seulement en compilant avec `pdflatex`) ; arêtes retour du TikZ/SVG traversant d'autres états.
* Le test `NFA.from_grammar_string("S -> aS | b").accepts("aab")` est `True` ici ; la doc v1 affichait
  `False` (probable bug de l'ancienne version).
* La doc v1 présentait deux incohérences : `eliminate_lambda` « corrigé » (§4) et « défaillant » (§41) ;
  un historique annonçant cinq correctifs mais n'en listant que deux.
* Valeurs de référence : `d` (a multiple de 3) → regex `(ab*ab*a|b)*`, monoïde de taille 3, 3 résiduels ;
  `(a|b)*abb` → 4 dérivées ; `table_6_1_a` → 5 états, minimal 3.
