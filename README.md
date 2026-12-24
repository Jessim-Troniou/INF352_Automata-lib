# Automates, expressions rationnelles et grammaires

Projet individuel INF352 · Licence 2 Informatique

`automata_extensions` étend [automata-lib](https://github.com/caleb531/automata)
de **Caleb Evans**. Le paquet permet de suivre le calcul d’un automate, de le
transformer et de comparer plusieurs constructions du même langage. Il utilise
l’héritage et des mixins sans modifier la bibliothèque installée.

- **Automates finis** — parcours, émondage, déterminisation, minimisation et comparaison de langages.
- **Expressions rationnelles** — construction de Thompson, dérivées de Brzozowski, élimination d’états et lemme d’Arden.
- **Grammaires et algèbre** — arbres de dérivation, classes de Myhill–Nerode et monoïde syntaxique.
- **Visualisation** — DOT, SVG, PNG, PDF, TikZ et lecture pas à pas dans une page HTML.

**[Manuel de référence en PDF](docs/Documentation.pdf)** · [242 exemples Python à copier](docs/EXEMPLES.md)

**[Démonstration Jupyter](notebooks/Demonstration.ipynb)** · [Présentation HTML hors ligne](notebooks/Presentation.html) · [Conducteur de la vidéo](notebooks/Conducteur.md)

Le manuel propose un sommaire cliquable, une étude de la minimisation et un
index alphabétique. Chaque fiche réunit les imports, les données, le code et
la sortie obtenue. Les méthodes communes portent le préfixe `Automate` dans
les titres. Utilisez la classe concrète indiquée dans chaque exemple.

[Algorithmes et complexités](docs/ALGORITHMES.md) · [Vérification des 62 objectifs](docs/VALIDATION.md) · [Licence MIT](LICENSE)

## Installation

Python **3.10 ou supérieur** et Git sont nécessaires pour les commandes suivantes.
Le fichier [pyproject.toml](pyproject.toml) fixe `automata-lib==9.2.0`.
Depuis un terminal, créez un environnement virtuel.

```bash
git clone https://github.com/Jessim-Troniou/INF352_Automata-lib.git
cd INF352_Automata-lib
python -m venv .venv
```

Activez-le avec `source .venv/bin/activate` sous Linux ou macOS, ou
`.\.venv\Scripts\Activate.ps1` sous Windows PowerShell. Installez ensuite
le paquet et les outils de test.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python examples/demo.py
```

L’installation simple `python -m pip install -e .` suffit pour utiliser le paquet.
Pour les sorties PNG et PDF, installez aussi [Graphviz](https://graphviz.org/download/)
et vérifiez `dot -V`. Si nécessaire, définissez `GRAPHVIZ_DOT` avec le chemin de
l’exécutable. Les sorties DOT, TikZ, HTML et `svg(engine="builtin")` fonctionnent sans
Graphviz. Pour `graph()`, ajoutez le paquet Python `graphviz`.
Les tests de compilation TikZ utilisent `pdflatex` avec TikZ et la classe `standalone`.

## Démonstration du TD 33

Pourquoi trois états suffisent-ils pour reconnaître les répétitions de `10` ?
Le notebook reprend les deux tables de l’exercice 33, puis confronte neuf
constructions au second automate. Le sommaire relie les dix chapitres aux
62 objectifs du sujet. Le premier chapitre explique pourquoi le mot `aa`
distingue la figure 6.3a du TD de celle du catalogue.

Dans l’environnement activé, depuis la racine du dépôt, lancez

```bash
python -m pip install -e ".[demo]"
python -m jupyter lab notebooks/Demonstration.ipynb
```

Redémarrez le noyau et exécutez toutes les cellules dans l’ordre.
Le chapitre 10 écrit dans `exports_inf352/` et remplace les fichiers de
démonstration du même nom. Sans la commande `dot`, les schémas sont
affichés en SVG et les deux exports PNG et PDF sont ignorés.

Pour consulter les résultats sans installation, téléchargez le fichier
[Presentation.html](notebooks/Presentation.html) et ouvrez-le dans un navigateur.
Les flèches gauche et droite changent de chapitre, celles du haut et du bas
parcourent les exemples. L’animation est interactive dans ce fichier et dans
JupyterLab après exécution. L’aperçu GitHub peut la masquer.

## Démarrage rapide

Un mot est accepté si son nombre de lettres `a` est divisible par trois.
Les lettres `b` laissent le compteur inchangé.

```python
from automata_extensions.fa import ExtendedDFA

d = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "2", "b": "1"},
                 "2": {"a": "0", "b": "2"}},
    initial_state="0", final_states={"0"},
)
print(d.run("aaab"))  # 0 → 1 → 2 → 0 → 0 → accept
assert d.accepts("aaab") and not d.accepts("aab")
minimal = d.trim().minimize()
assert len(minimal.states) == 3
print(d.to_regex_arden())  # (ab*ab*a|b)*
for regex in (minimal.to_regex(), d.to_regex_arden(), d.to_regex_optimum()):
    assert d.is_equivalent(regex.to_dfa(d.input_symbols))
```

![Compteur modulo trois](docs/img/compteur_mod3.png)

La fonction `course_automata()` fournit 41 automates issus des exercices du cours.
Pour régénérer les figures du dépôt, lancez `python examples/generate_diagrams.py`
avec Graphviz installé.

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
tests/                  tests pytest et comparaisons indépendantes
docs/ALGORITHMES.md     tableau point du sujet → méthode → complexité
```

### Ce que l’extension ajoute à automata-lib

Les mixins regroupent les opérations par domaine. Les classes étendues héritent
des classes officielles et laissent les fichiers du paquet installé intacts.
Les méthodes standard appellent la version 9.2.0 de la bibliothèque. Elles
adaptent les arguments et les résultats pour rester utilisables dans le TD.

| Opération | Calcul de la bibliothèque | Apport de l’extension |
|---|---|---|
| Complétion et complément | `DFA.to_complete`, `DFA.complement` | Nom du puits, choix explicite de la minimisation |
| Union, intersection et différence | Opérations de `DFA` sur les couples accessibles | Entrées mixtes, produit avec une condition finale au choix |
| Déterminisation | `DFA.from_nfa` | Sous-ensembles visibles, ensemble vide ajouté seulement s’il est atteint |
| Minimisation | `DFA.minify` sur un automate complet | Classes nommées, table des paires et suffixes témoins pour expliquer le résultat |
| Langages | Union, concaténation, étoile, renversement et entrelacement de `NFA` | Conversion des DFA et conservation des méthodes étendues |
| Expressions | `NFA.from_regex` et passage par `GNFA.to_regex` sur la syntaxe commune | Arbres de Thompson, symboles littéraux, ordre d’élimination explicite, dérivées et Arden |

`eliminate_lambda()` applique la méthode native, qui peut supprimer des états
inaccessibles. `remove_epsilon_transitions()` conserve tous les états pour
comparer les transitions avant et après le calcul. Pour le renversement,
la bibliothèque ajoute un état de départ auxiliaire. La double construction
de Brzozowski travaille directement sur les ensembles de départ pour éviter
de conserver cet état dans le minimum.

Les méthodes de graphe utilisent les mêmes trois opérations internes pour les
DFA, NFA et GNFA. Les étiquettes des GNFA sont des expressions rationnelles.
Les traitements qui exigent des lettres individuelles leur sont donc inapplicables.
La chaîne vide représente ε. Les méthodes de transformation préservent les
objets d’origine. Des méthodes natives peuvent mettre en cache leurs résultats.

## Exemples indépendants

### Pourquoi compléter avant de prendre le complément ?

L’état 3 est inaccessible et 4 est un puits. Le mot `aa` bloque à l’état 1.
Le mot `bb` aboutit dans le puits. Le complément doit accepter les deux.

```python
from automata_extensions.fa import ExtendedDFA

messy = ExtendedDFA(
    states=set("01234"), input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "4"}, "1": {"b": "2"}, "2": {"a": "2"},
                 "3": {"a": "2"}, "4": {"a": "4", "b": "4"}},
    initial_state="0", final_states={"2"}, allow_partial=True,
)
assert messy.trim().states == {"0", "1", "2"}
assert messy.states_trace("aa")[-1] == frozenset()
assert messy.states_trace("bb")[-1] == {"4"}
assert all(messy.complement().accepts(w) for w in ("aa", "bb"))
```

| avant | après `trim()` |
|---|---|
| ![](docs/img/emonde_avant.png) | ![](docs/img/emonde_apres.png) |

### Quels états peut-on fusionner ?

L’automate de la table 6.1a passe de cinq à trois états. Un tiret dans la
table indique deux états équivalents. Un nombre donne la longueur minimale
d’un mot qui distingue les deux états.

```python
from automata_extensions.examples import course_automata

table = course_automata()["table_6_1_a"]
print(table.pair_table_str(show_round=True))
assert table.equivalence_classes() == [{"0", "4"}, {"1", "2"}, {"3"}]
assert len(table.minimize().states) == 3
```

| avant | après `minimize()` |
|---|---|
| ![](docs/img/minimisation_avant.png) | ![](docs/img/minimisation_apres.png) |

### Comment reconnaître les mots qui se terminent par abb ?

```python
from automata_extensions.regex import parse_regex

r = parse_regex("(a|b)*abb")
assert r.derivative_word("abb").nullable()
assert len(r.all_derivatives()) == 4
assert r.to_dfa().is_equivalent(r.to_nfa())
assert r.accepts("babb") and not r.accepts("abba")
```

| Thompson (ε-NFA) | automate des dérivées (DFA) |
|---|---|
| ![](docs/img/thompson.png) | ![](docs/img/derivees_brzozowski.png) |

### Que change une transition ε ?

```python
from automata_extensions.examples import course_automata

n = course_automata()["fig_8_1_a"]
assert n.epsilon_closure("0") == {"0", "3"}
assert n.is_equivalent(n.remove_epsilon_transitions())
assert n.is_equivalent(n.determinize())
```

| ε-NFA | déterminisé |
|---|---|
| ![](docs/img/epsilon_nfa.png) | ![](docs/img/epsilon_nfa_determinise.png) |

### Comment construire un arbre de dérivation ?

```python
from automata_extensions.grammar import Grammar
from automata_extensions.fa import ExtendedNFA

grammar = Grammar.from_string("S -> aSb | ε")
tree = grammar.parse("aabb")
assert tree is not None
print(tree.to_bracket())  # [S [a] [S [a] [S [ε]] [b]] [b]]
assert grammar.parse("aab") is None
assert ExtendedNFA.from_grammar_string("S -> aS | b").accepts("aab")
```

`ParseTree` offre `leftmost_derivation()`, `rightmost_derivation()`, `draw()` (ASCII), `to_dot()` et
`to_svg()` ([exemple](docs/img/arbre_anbn.svg)). L'analyse accepte aussi les grammaires non régulières
(ε-règles, règles unité, récursivité gauche).

**Visualisation.** `dot()`, `tikz()`, `latex()` (document compilable, voir
[`docs/exemple_tikz.tex`](docs/exemple_tikz.tex)), `svg()`, `png()`, `pdf()` et
`animate("aaab")` : page HTML autonome pas à pas ([exemple](docs/exemple_animation.html)).

## Vérification et limites

Lancez `python -m pytest -q -rs` pour voir les résultats et les éventuels tests
ignorés. Les tests exécutent les exemples Python ci-dessus, comparent les calculs
sur mots courts à une simulation indépendante et vérifient l’équivalence de
langages avec les classes de la bibliothèque d’origine. La minimisation et la
déterminisation conservent le langage. Le renversement produit le langage miroir
et le complément inverse l’acceptation sur l’alphabet donné.

- Un automate est immuable. Certaines opérations peuvent renvoyer le même objet
  lorsque la transformation est inutile, par exemple `complete()` sur un DFA complet.
- Dans les transitions, la chaîne vide `""` représente ε. Dans une expression
  rationnelle, `()` désigne le mot vide et `∅` le langage vide. Les opérateurs
  sont `| * + ?`. Les espaces sont ignorés sauf si on les protège avec une barre
  oblique inverse, par exemple `parse_regex(r"a\ b")` pour le mot `a b`.
- Les comparaisons de langages exigent le même alphabet. Les opérations sur les
  lettres ne s’appliquent pas directement aux étiquettes rationnelles des GNFA.
- Une chaîne se lit caractère par caractère. Pour un alphabet comportant des
  jetons de plusieurs caractères, passez des séquences telles que `["go"]`.
  Les témoins, représentants des résiduels et mots du monoïde sont alors des
  tuples, y compris `()` pour le mot vide. Sur les alphabets du TD, ils
  restent des chaînes. Pour les jetons longs, gardez l’arbre de l’expression.
  Sa représentation textuelle ne conserve pas toujours les limites des jetons.
- La déterminisation et la taille des expressions produites peuvent croître
  exponentiellement. `to_regex_optimum()` compare plusieurs ordres d’élimination
  sans garantir l’optimum global.

## Licence et attribution

Le texte de la [licence MIT](LICENSE) de
[Caleb Evans, automata-lib 9.2.0](https://pypi.org/project/automata-lib/9.2.0/)
est conservé. Le [compte rendu](COMPTE_RENDU.md) distingue la version actuelle de la
synthèse historique. Le [guide de vérification](docs/VALIDATION.md) relie les
62 objectifs aux tests correspondants.
