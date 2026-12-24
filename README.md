# automata_extensions

Extension **pédagogique** de la bibliothèque Python [`automata-lib`](https://pypi.org/project/automata-lib/)
(version figée **9.2.0**) : algorithmes classiques sur les automates finis, expressions rationnelles
(dérivées de Brzozowski), grammaires régulières, arbres de dérivation, équations de langages,
monoïde syntaxique, visualisation (DOT, SVG, TikZ, animation HTML).

* La bibliothèque d'origine **n'est jamais modifiée** : tout est ajouté par **héritage + mixins**.
* Les automates restent **immuables** : chaque méthode renvoie un *nouvel* objet
  (`dfa2 = dfa.trim()`), donc tout est **composable** : `dfa.trim().minimize().to_regex()`.
* Les algorithmes sont écrits pour être **lisibles** et proches des démonstrations du cours
  (pas d'optimisation prématurée). Chaque méthode a une docstring avec sa **complexité**.

La correspondance point par point avec le cahier des charges (62 points) et le tableau des
complexités sont dans **[`docs/ALGORITHMES.md`](docs/ALGORITHMES.md)**.

## Installation

```bash
pip install -e .                      # installe automata-lib==9.2.0 et le paquet
pip install -e ".[dev]"               # + pytest
python -m pytest                      # à la racine du projet
```

Graphviz est **facultatif** : `dot()`, `tikz()`, `latex()`, `animate()` et `svg(engine="builtin")`
fonctionnent sans lui. `png()`, `pdf()` et `svg()` (moteur Graphviz) ont besoin du programme `dot`
(Windows : `winget install Graphviz.Graphviz`). Si `dot` n'est pas dans le `PATH`, indiquez-le avec
la variable d'environnement `GRAPHVIZ_DOT` (ce qui évite aussi les conflits de DLL avec `pygraphviz`
/ `manim`, puisque `dot` est lancé comme **sous-processus**).

## Démarrage rapide

```python
from automata_extensions.fa import ExtendedDFA

d = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "2", "b": "1"}, "2": {"a": "0", "b": "2"}},
    initial_state="0", final_states={"0"})            # nombre de a multiple de 3

d.accessible_states()          # frozenset({'0', '1', '2'})
d.run("aaab")                  # 0 → 1 → 2 → 0 → 0 → accept
d.trim().minimize().to_regex() # (ab*ab*a|b)*  (objet Regex ; str() donne le texte)
```

![automate](docs/img/compteur_mod3.png)

Un tour complet (reproductible) : `python examples/demo.py`. Régénérer les schémas :
`python examples/generate_diagrams.py`. Les 41 automates de votre cours (figures 3.1, 6.1, 7.x, 8.1,
10.x…) sont disponibles prêts à l'emploi :

```python
from automata_extensions.examples import course_automata
course_automata()["table_6_1_a"].minimize()
```

## Architecture

```
automata_extensions/
  fa/
    base.py             ExtendedFA   = AnalyseMixin + ConversionMixin + GrammarMixin + VisualisationMixin + FA
    dfa.py  nfa.py  gnfa.py         ExtendedDFA / ExtendedNFA / ExtendedGNFA  (mixins propres + classe de la bibliothèque)
    fa_mixins/          algorithmes écrits UNE fois pour DFA, NFA et GNFA
    dfa_mixins/         complétion, complément, produit, minimisation, monoïde, résiduels, préfixes…
    nfa_mixins/         déterminisation, Thompson, grammaires → NFA
    generalized.py      automate généralisé normalisé et élimination d'états
  regex/                AST immuable, constructeurs intelligents, parseur, dérivées
  grammar/              Grammar, Rule, ParseTree, Derivation
  equations.py          lemme d'Arden et système d'équations
  examples.py           les 41 automates du cours
  utils/                ordre déterministe des états, fabriques, dessin SVG intégré
tests/                  pytest (840 tests), oracles indépendants
docs/ALGORITHMES.md     tableau point du sujet → méthode → complexité
```

**Pourquoi des mixins ?** Un mixin ajoute des méthodes sans état ni `__init__`, il se place *avant* la
classe de la bibliothèque dans l'héritage (`ExtendedDFA(…mixins…, ExtendedFA, DFA)`), reste visible des
IDE et de `mypy`, et ne cache aucune modification (contrairement au monkey patching).

**Un seul endroit pour les algorithmes de graphe.** Chaque classe concrète ne fournit que trois
crochets : `_edges()` (liste de `(source, étiquette, cible)`), `_initial()` et `_finals()`. Tout le
reste (BFS, accessibilité, SCC, cycles, DOT…) est écrit sur ces crochets, donc valable pour un DFA,
un NFA (ε compris) et un GNFA (étiquettes = regex ; les algorithmes qui lisent des *lettres* lèvent
`NotImplementedError`).

**Conventions.** Les ensembles renvoyés sont des `frozenset` ; l'ordre de parcours est déterministe
(`state_key` trie même des états hétérogènes ou des frozensets) ; ε s'écrit `''` comme dans
`automata-lib` ; une méthode ne modifie jamais `self` ; pas de cache (un BFS est refait à chaque
appel : simple, correct, et sans état caché dans un objet immuable).

## Exemples (sorties réellement obtenues)

**Émondage, complétion, complément.** `messy` est partiel, avec un état inaccessible (3) et un état
puits (4).

| avant | après `trim()` |
|---|---|
| ![](docs/img/emonde_avant.png) | ![](docs/img/emonde_apres.png) |

```python
messy.complement().accepts("bb")   # True : sans complétion préalable ce serait faux
```

**Minimisation** (remplissage de table) : `table_6_1_a` passe de 5 à 3 états.

```text
>>> print(table_6_1_a.pair_table_str(show_round=True))     # numéro du tour = longueur du plus petit mot séparant
  0 1 2 3
1 1
2 1 -
3 0 0 0
4 - 1 1 0
>>> table_6_1_a.equivalence_classes()
[{0, 4}, {1, 2}, {3}]      # affichage simplifié de frozensets
```

| avant | après `minimize()` |
|---|---|
| ![](docs/img/minimisation_avant.png) | ![](docs/img/minimisation_apres.png) |

**Trois façons d'obtenir une expression rationnelle** (même langage) :

```text
to_regex()         b*|b*ab*a(ab*ab*a|b)*ab*     # élimination d'états, ordre lexicographique
to_regex_arden()   (ab*ab*a|b)*                 # lemme d'Arden
to_regex_optimum() (ab*ab*a|b)*                 # meilleur résultat sur plusieurs ordres
```

`d.equation_system()` donne le système `X_0 = bX_0 | aX_1 | ()` … et `solve().steps` le détail de la
résolution.

**Dérivées de Brzozowski.**

```python
r = parse_regex("(a|b)*abb")
r.derivative("a")             # (a|b)*abb|bb
r.derivative_word("abb")      # ((a|b)*abb)?     (nullable : abb est accepté)
len(r.all_derivatives())      # 4  → l'automate des dérivées a 4 états
```

| Thompson (ε-NFA) | automate des dérivées (DFA) |
|---|---|
| ![](docs/img/thompson.png) | ![](docs/img/derivees_brzozowski.png) |

**ε-NFA → DFA** (`fig_8_1_a`) : `epsilon_closure("0") = {0, 3}` ; sans ε : 5 états ; DFA : 6 états.

| ε-NFA | déterminisé |
|---|---|
| ![](docs/img/epsilon_nfa.png) | ![](docs/img/epsilon_nfa_determinise.png) |

**Langages comme ensembles.** `d.counterexample(e)` renvoie le plus court mot qui sépare deux
automates (`'a'` dans la démo) ; `is_included_in`, `is_equivalent`, `is_disjoint_from`,
`is_isomorphic_to` ; une erreur explicite (`ValueError`) si les alphabets diffèrent.

**Grammaires et arbres de dérivation.**

```text
>>> print(d.to_grammar())
0 -> a1 | b0 | ε
1 -> a2 | b1
2 -> a0 | b2
>>> d.derivation_tree("aaa").sequence()
'0 => a1 => aa2 => aaa0 => aaa'
>>> Grammar.from_string("S -> aSb | ε").parse("aabb").to_bracket()
'[S [a] [S [a] [S [ε]] [b]] [b]]'
>>> ExtendedNFA.from_grammar_string("S -> aS | b").accepts("aab")
True
```

`ParseTree` offre `leftmost_derivation()`, `rightmost_derivation()`, `draw()` (ASCII), `to_dot()` et
`to_svg()` ([exemple](docs/img/arbre_anbn.svg)). L'analyse accepte aussi les grammaires non régulières
(ε-règles, règles unité, récursivité gauche).

**Visualisation.** `dot()`, `tikz()`, `latex()` (document compilable, voir
[`docs/exemple_tikz.tex`](docs/exemple_tikz.tex)), `svg()`, `png()`, `pdf()` et
`animate("aaab")` : page HTML autonome pas à pas ([exemple](docs/exemple_animation.html)).

## Tests

`python -m pytest` (à la racine). La suite contient 840 cas :

* chaque algorithme avec cas nominal, cas limite, automate vide, un seul état, états inaccessibles,
  états puits, plusieurs composantes ;
* des **oracles indépendants** (simulation brute sur la table de transitions ; module `re` de Python
  pour les expressions rationnelles), de sorte que le code n'est jamais validé par lui-même ;
* des tests de propriétés sur les 41 automates du cours (minimiser/déterminiser/renverser/complémenter
  conservent le langage, l'automate résiduel est isomorphe au minimal, etc.) ;
* immutabilité : aucune méthode ne modifie son récepteur ;
* le code LaTeX produit est **réellement compilé** avec `pdflatex` (test ignoré si `pdflatex` est absent) :
  c'est ce test qui a révélé une option de flèche obsolète que les tests purement textuels ne voyaient pas.

La suite a aussi été éprouvée par **test de mutation** : 24 bugs volontaires (mauvais sens du graphe
dans `coaccessible_states`, complétion oubliée dans `complement`, boucle oubliée dans l'étoile…) ont
été injectés dans une copie du code, et chacun fait échouer au moins un test.

## Limites connues — à lire

1. **Environnement de test.** Les tests ont été écrits et exécutés dans un environnement *sans accès
   réseau* : ni `automata-lib` 9.2.0 ni `pytest` n'étaient installables. Ils ont été lancés avec un
   mini-lanceur et une **imitation minimale** de l'API d'`automata-lib` (constructeurs à arguments
   nommés, attributs figés, validation de base). Le code n'utilise de la bibliothèque que son API
   publique (constructeurs, `states`, `input_symbols`, `transitions`, `initial_state`, `final_states`,
   `allow_partial`, et `final_state` pour le GNFA). **Première chose à faire chez vous :**
   `pip install -e ".[dev]" && python -m pytest`. Si un test échoue contre la vraie bibliothèque,
   c'est très probablement un détail de validation (voir 2 et 3).
2. **Méthodes surchargées.** `ExtendedDFA.complement/union/intersection/difference`,
   `ExtendedNFA.union/kleene_star/reverse/eliminate_lambda/from_regex` remplacent les versions de la
   bibliothèque avec des signatures compatibles. Les autres noms de la bibliothèque (`minify`,
   `to_complete`, `concatenate`, `left_quotient`, `right_quotient`, `isempty`…) sont intacts ; les
   quotients par un *mot* s'appellent `left_quotient_word` / `right_quotient_word`.
3. **GNFA.** `ExtendedGNFA` reprend les algorithmes de graphe et les dessins ; `to_regex()` reste
   celui de la bibliothèque. Sa construction dépend de la validation de `GNFA` en 9.2.0, non vérifiée
   ici (le test correspondant se saute s'il ne peut pas construire l'objet).
4. **Syntaxe des regex.** `parse_regex` / `from_regex` acceptent `| * + ?`, les parenthèses, `()` (mot
   vide), `∅` et `\` pour échapper. Les extensions de la bibliothèque (`.`, `&`, `^`, classes) ne sont
   pas gérées. `str(regex)` écrit `()` pour ε et `∅` pour le langage vide.
5. **Exemples du cours.** Dans `exemple_automates.py`, `'ϵ'`/`'eps'` sont des symboles ordinaires pour la
   bibliothèque ; `course_automata()` les convertit en vraies ε-transitions (`''`).
6. **Complexité.** Le remplissage de table est en O(n³k) (pas Hopcroft) et `isomorphism_to` est
   exponentiel dans le pire cas pour un NFA : choix assumés (pédagogie). `to_regex` peut produire des
   expressions très grandes ; `to_regex_optimum()` essaie plusieurs ordres mais ne garantit pas
   l'optimum global.
7. **Bug de `cached_method` (historique de la doc v1).** Cette version ne contient pas de
   monkey-patch : si `(d - d).isempty()` lève `RuntimeError: Bound object has been garbage collected`
   sur un objet temporaire, liez d'abord le résultat à un nom (`r = d - d; r.isempty()`) ou utilisez
   `is_empty()` de ce paquet.

## Différences avec la documentation v1

Même API de base (`accessible_states`, `trim`, `minimize`, `to_regex_arden`, `syntactic_monoid`…), plus :
dérivées de Brzozowski et AST de regex, vrais arbres de dérivation (`ParseTree`) et grammaires non
régulières, `equation_system()`, `elimination_steps()`, `counterexample()`, `distinguishing_word()`,
`shuffle()`, `states_trace()` / `run()` pour les NFA, ensembles renvoyés en `frozenset`. Différences :
`to_regex*()` renvoient un objet `Regex` (`str()` pour le texte) ; `product(other, is_final)` appelle
`is_final(p_final: bool, q_final: bool)` ; `quotient_by` renvoie un NFA ; le dessin DOT fusionne les arêtes
parallèles ; `from_grammar_string("S -> aS | b")` accepte bien `aab`.
