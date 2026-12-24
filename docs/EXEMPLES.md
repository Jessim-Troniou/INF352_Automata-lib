# Exemples exécutables de l’API

Les 242 fiches suivent la numérotation du [manuel PDF](Documentation.pdf).
Cliquez sur le bouton de copie du bloc Python de votre choix. Les imports et
les données nécessaires sont répétés pour que chaque exemple soit autonome.

Depuis la racine du dépôt, dans un environnement virtuel actif, lancez
`python -m pip install -e ".[dev]"` et `python -m pip install graphviz`.
Les exports PNG et PDF demandent aussi [Graphviz](https://graphviz.org/download/)
et sa commande `dot`. Exécutez les exemples de fichiers dans un dossier vide.

Dans les titres, **Automate** désigne une méthode commune. Les classes concrètes
à importer sont celles qui figurent dans les exemples. Les signatures omettent
le récepteur implicite et les annotations. Les sorties reproduisent l’exécution
avec automata-lib 9.2.0 sous Linux.

## Accès par chapitre

- [Construire un automate](#chapitre-01)
- [Parcours et émondage](#chapitre-02)
- [Lire un mot](#chapitre-03)
- [Déterminiser et compléter](#chapitre-04)
- [Comparer les langages](#chapitre-05)
- [Combiner et décaler](#chapitre-06)
- [Minimiser un automate](#chapitre-07)
- [Transformer et composer](#chapitre-08)
- [Services des NFA](#chapitre-09)
- [Expressions rationnelles](#chapitre-10)
- [Construire un arbre de regex](#chapitre-11)
- [Élimination et équations](#chapitre-12)
- [Grammaires et dérivations](#chapitre-13)
- [Explorer un arbre](#chapitre-14)
- [Exporter et présenter](#chapitre-15)
- [Outils de construction](#chapitre-16)
- [Fonctions auxiliaires](#chapitre-17)
- [Architecture des mixins](#chapitre-18)

<a id="chapitre-01"></a>

## 01 · Construire un automate

### 001 · `course_automata()`

Renvoie un dictionnaire de 41 automates du cours. Les identifiants sont ceux des figures et des tables. Les transitions ε utilisent la chaîne vide.

```python
from automata_extensions.examples import course_automata
catalogue = course_automata()
print(len(catalogue), catalogue["fig_3_1_a"].accepts("aa"))
```

**Sortie**

```text
41 True
```

### 002 · `ExtendedFA`

Base commune des trois familles. On utilise une classe concrète pour définir les transitions. Les opérations de graphe sont partagées.

```python
from automata_extensions import ExtendedFA
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(isinstance(d, ExtendedFA))
```

**Sortie**

```text
True
```

### 003 · `ExtendedDFA(*, states, input_symbols, transitions, initial_state, final_states, allow_partial=False)`

Une seule cible par couple état et lettre. Indiquer allow_partial=True si une transition manque. Ici, toute suite non vide de a est acceptée.

```python
from automata_extensions import ExtendedDFA
d = ExtendedDFA(states={0, 1}, input_symbols={"a"},
    transitions={0: {"a": 1}, 1: {"a": 1}},
    initial_state=0, final_states={1})
print(d.accepts(""), d.accepts("aa"))
```

**Sortie**

```text
False True
```

### 004 · `ExtendedNFA(*, states, input_symbols, transitions, initial_state, final_states)`

Chaque transition mène à un ensemble. La clé vide permet de changer d’état sans consommer de lettre. Le mot vide est donc accepté ici.

```python
from automata_extensions import ExtendedNFA
n = ExtendedNFA(states={0, 1}, input_symbols={"a"},
    transitions={0: {"": {1}}, 1: {"a": {1}}},
    initial_state=0, final_states={1})
print(n.accepts(""), n.accepts("a"))
```

**Sortie**

```text
True True
```

### 005 · `ExtendedGNFA(*, states, input_symbols, transitions, initial_state, final_state)`

Une case relie une source à une destination par une expression rationnelle. None signifie absence d’arc. Le constructeur impose un seul état final.

```python
from automata_extensions import ExtendedGNFA
h = ExtendedGNFA(states={"i", "f"}, input_symbols={"a"},
    transitions={"i": {"f": "a*"}, "f": {}},
    initial_state="i", final_state="f")
print(h.initial_state, h.final_state)
```

**Sortie**

```text
i f
```

### 006 · `ExtendedGNFA.trim()`

Conserve les états utiles et les deux extrémités obligatoires. Pour le langage vide, les extrémités restent déconnectées.

```python
from automata_extensions import ExtendedGNFA
h = ExtendedGNFA(states={"i", "f"}, input_symbols={"a"},
    transitions={"i": {"f": "a*"}, "f": {}},
    initial_state="i", final_state="f")
print(sorted(h.trim().states))
```

**Sortie**

```text
['f', 'i']
```

### 007 · `ExtendedGNFA.to_regex()`

Élimine les états avec la méthode native de la bibliothèque. Le résultat est du texte ou None pour le langage vide, contrairement à l’objet Regex des DFA et NFA.

```python
from automata_extensions import ExtendedGNFA
h = ExtendedGNFA(states={"i", "f"}, input_symbols={"a"},
    transitions={"i": {"f": "a*"}, "f": {}},
    initial_state="i", final_state="f")
print(h.to_regex())
```

**Sortie**

```text
a*
```


<a id="chapitre-02"></a>

## 02 · Parcours et émondage

### 008 · `Automate.bfs(start=None)`

Explore par distance croissante depuis l’état initial ou start. Une file et des voisins triés donnent un ordre reproductible.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.bfs())
```

**Sortie**

```text
['0', '1', '2', '3', '4']
```

### 009 · `Automate.dfs(start=None, recursive=False)`

Compare la pile explicite et la récursion sur les mêmes voisins. La version itérative convient mieux aux graphes profonds.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.dfs(), f.dfs(recursive=True))
```

**Sortie**

```text
['0', '1', '2', '3', '4'] ['0', '1', '2', '3', '4']
```

### 010 · `Automate.accessible_states()`

Renvoie tous les états joignables depuis le départ, y compris le départ. Un puits peut donc être accessible.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.accessible_states()))
```

**Sortie**

```text
['1', '2', '3']
```

### 011 · `Automate.is_accessible(state)`

Teste si un chemin atteint cet état. Un identifiant absent de l’automate déclenche ValueError.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_accessible("3"))
```

**Sortie**

```text
True
```

### 012 · `Automate.coaccessible_states()`

Parcourt les arcs en sens inverse depuis les états finaux. Le puits 3 ne peut rejoindre aucun état final.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.coaccessible_states()))
```

**Sortie**

```text
['1', '2']
```

### 013 · `Automate.is_coaccessible(state)`

Vérifie si une continuation peut encore aboutir à une acceptation depuis l’état donné.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_coaccessible("3"))
```

**Sortie**

```text
False
```

### 014 · `Automate.useful_states()`

Calcule l’intersection des états accessibles et coaccessibles. Chaque état retenu se trouve sur un parcours acceptant.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.useful_states()))
```

**Sortie**

```text
['1', '2']
```

### 015 · `Automate.is_trim()`

Vérifie que chaque état est utile. Un automate du langage vide peut conserver un état initial obligatoire et échouer à ce test.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_trim(), d.trim().is_trim())
```

**Sortie**

```text
False True
```

### 016 · `Automate.trim()`

Restreint les transitions aux états utiles. Le DFA obtenu peut être partiel. L’original reste disponible et le langage est conservé.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
p = d.trim()
print(sorted(p.states), p.accepts("aa"))
```

**Sortie**

```text
['1', '2'] True
```

### 017 · `Automate.reachable_states(state)`

Utilise un état de départ explicite. Le chemin de longueur nulle compte aussi.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.reachable_states("2")))
```

**Sortie**

```text
['2', '3']
```

### 018 · `Automate.successors_graph(state)`

Renvoie les voisins sortants immédiats, sans tenir compte des lettres et sans doublons.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.successors_graph("1")))
```

**Sortie**

```text
['2', '3']
```

### 019 · `Automate.predecessors_graph(state)`

Recense les sources des arcs entrant dans cet état. Une boucle fait apparaître l’état lui-même.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.predecessors_graph("3")))
```

**Sortie**

```text
['1', '2', '3']
```

### 020 · `Automate.induced_subautomaton(states)`

Ne garde que les arcs internes aux états choisis. Le départ doit rester présent, ainsi que l’état final pour un GNFA.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
p = d.induced_subautomaton({"1", "2"})
print(p.accepts("a"), p.is_complete())
```

**Sortie**

```text
True False
```

### 021 · `Automate.strongly_connected_components()`

Tarjan regroupe les états mutuellement joignables. Chaque composante est un frozenset, même pour un sommet isolé.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print([sorted(c) for c in d.strongly_connected_components()])
```

**Sortie**

```text
[['1'], ['2'], ['3']]
```

### 022 · `Automate.is_strongly_connected()`

Teste si le graphe entier forme une unique composante fortement connexe.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
print(e.is_strongly_connected())
```

**Sortie**

```text
True
```

### 023 · `Automate.has_cycle()`

Détecte un retour vers un sommet du parcours en cours, y compris hors de la partie accessible depuis l’état initial.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.has_cycle())
```

**Sortie**

```text
True
```

### 024 · `Automate.has_cycle_from(state)`

Cherche un cycle atteignable depuis l’état indiqué. Le cycle n’a pas à repasser par cet état.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.has_cycle_from("1"))
```

**Sortie**

```text
True
```

### 025 · `Automate.is_empty()`

Un langage est vide si aucun état final n’est accessible. Retirer un langage de lui-même donne un exemple vide.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_empty(), d.difference(d).is_empty())
```

**Sortie**

```text
False True
```

### 026 · `Automate.is_finite()`

Un cycle utile qui consomme une lettre produit une infinité de mots. Les cycles exclusivement étiquetés ε ne suffisent pas.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_finite())
```

**Sortie**

```text
False
```


<a id="chapitre-03"></a>

## 03 · Lire un mot

### 027 · `Automate.accepts(word)`

Renvoie un booléen. Une lettre étrangère à l’alphabet entraîne un rejet. On peut aussi fournir une liste de symboles.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print([d.accepts(w) for w in ("", "a", "ab", "x")])
```

**Sortie**

```text
[False, True, False, False]
```

### 028 · `Automate.states_trace(word)`

Donne les configurations successives, départ compris. Les ensembles incluent les chemins ε. Une lettre inconnue déclenche ValueError.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print([sorted(c) for c in n.states_trace("ab")])
```

**Sortie**

```text
[['0', '3'], ['1', '2', '4'], ['0', '1', '3']]
```

### 029 · `Automate.run(word)`

Produit un objet Run contenant le mot, les configurations, la décision et une erreur éventuelle. Une lettre inconnue n’interrompt pas le programme.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
r = n.run("ab")
print(r.accepted, r.path())
```

**Sortie**

```text
True {0,3} → {1,2,4} → {0,1,3} → accept
```

### 030 · `Automate.execution_trace(word)`

Liste les triplets source, lettre et destination. Les configurations non déterministes sont représentées par des ensembles figés.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.execution_trace("ab"))
```

**Sortie**

```text
[('1', 'a', '2'), ('2', 'b', '3')]
```

### 031 · `Run(word, configurations, accepted, error=None)`

Résultat figé d’une lecture. Le champ error vaut None en l’absence d’erreur. La première configuration précède la lecture.

```python
from automata_extensions.fa.fa_mixins.word import Run
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
w = n.run("ab")
print(isinstance(w, Run), w.word, w.error)
```

**Sortie**

```text
True ('a', 'b') None
```

### 032 · `Run.path()`

Transforme les configurations en une chaîne lisible terminée par la décision. La conversion str(w) présente le même parcours.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
w = n.run("ab")
print(str(w) == w.path(), w.path())
```

**Sortie**

```text
True {0,3} → {1,2,4} → {0,1,3} → accept
```


<a id="chapitre-04"></a>

## 04 · Déterminiser et compléter

### 033 · `Automate.is_deterministic()`

Teste l’absence de transitions ε et l’unicité des cibles par lettre. La classe Python ne suffit pas pour conclure.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.is_deterministic(), n.determinize().is_deterministic())
```

**Sortie**

```text
False True
```

### 034 · `Automate.epsilon_closure(state)`

Atteint tous les états joignables sans lire de symbole. Cette fermeture contient toujours l’état source.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(sorted(n.epsilon_closure("0")))
```

**Sortie**

```text
['0', '3']
```

### 035 · `Automate.epsilon_closure_of_set(states)`

Réunit les fermetures des états fournis en un seul parcours. Chaque état doit appartenir à l’automate.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(sorted(n.epsilon_closure_of_set({"0", "4"})))
```

**Sortie**

```text
['0', '2', '3', '4']
```

### 036 · `Automate.remove_epsilon_transitions()`

Propage les transitions et la finalité à travers les fermetures ε en gardant les états. Plusieurs cibles restent possibles.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
p = n.remove_epsilon_transitions()
print(p.is_equivalent(n), all("" not in r for r in p.transitions.values()))
```

**Sortie**

```text
True True
```

### 037 · `ExtendedNFA.eliminate_lambda()`

Délègue la suppression des transitions ε à automata-lib. Cette variante retire aussi les états devenus inaccessibles.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.eliminate_lambda().is_equivalent(n))
```

**Sortie**

```text
True
```

### 038 · `ExtendedNFA.determinize()`

Conserve les sous-ensembles de DFA.from_nfa. Si une transition manque, complete ajoute l’ensemble vide comme puits.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
a = n.determinize()
print(len(a.states), sorted(a.initial_state), a.is_complete())
```

**Sortie**

```text
6 ['0', '3'] True
```

### 039 · `ExtendedNFA.to_dfa()`

Convertit un NFA en DFA par déterminisation. Le langage est conservé même si les noms des états changent.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.to_dfa().is_equivalent(n))
```

**Sortie**

```text
True
```

### 040 · `ExtendedDFA.to_dfa()`

Sur un DFA, la conversion renvoie la même instance immuable. Aucune reconstruction n’est nécessaire.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.to_dfa() is d)
```

**Sortie**

```text
True
```

### 041 · `ExtendedDFA.is_complete()`

Pour chaque état du DFA, vérifie la présence d’une transition par lettre. L’émondage peut supprimer des transitions.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_complete(), d.trim().is_complete())
```

**Sortie**

```text
True False
```

### 042 · `ExtendedDFA.complete(trap_state=None)`

Ajoute un puits et y dirige les transitions manquantes. Un nom déjà utilisé est refusé si un puits est nécessaire.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
p = d.trim().complete(trap_state="P")
print(sorted(p.states), p.is_complete())
```

**Sortie**

```text
['1', '2', 'P'] True
```

### 043 · `ExtendedDFA.complement(retain_names=False, minify=False)`

Complète, puis appelle le complément natif. Avec minify=True, minimise le résultat. retain_names garde alors un représentant par classe.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
p = d.trim().complement(minify=True)
print(p.accepts("ab"), p.accepts("a"))
```

**Sortie**

```text
True False
```

### 044 · `ExtendedNFA.complement(retain_names=False, minify=False)`

Le complément d’un NFA passe par la déterminisation. Il renvoie un DFA sur le même alphabet.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.accepts("ab"), n.complement().accepts("ab"))
```

**Sortie**

```text
True False
```


<a id="chapitre-05"></a>

## 05 · Comparer les langages

### 045 · `ExtendedDFA.product(other, is_final=lambda a, b: a and b)`

Reprend les couples accessibles de l’intersection native. Le prédicat décide lesquels sont finaux. Ici, on demande le ou exclusif.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
x = d.product(e, lambda p, q: p != q)
print(x.accepts("aa"), x.accepts("a"))
```

**Sortie**

```text
True False
```

### 046 · `ExtendedDFA.union(other, *, retain_names=False, minify=False)`

Accepte si au moins une composante du produit accepte. Comme pour les autres opérations de produit, les alphabets doivent coïncider.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(d.union(e).accepts("ab"))
```

**Sortie**

```text
True
```

### 047 · `ExtendedDFA.intersection(other, *, retain_names=False, minify=False)`

Exige deux acceptations simultanées. Ici, seules les suites de a dont la longueur vaut 1 modulo 3 conviennent.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
p = d.intersection(e, minify=True)
print(p.accepts("a"), p.accepts("ab"))
```

**Sortie**

```text
True False
```

### 048 · `ExtendedDFA.difference(other, *, retain_names=False, minify=False)`

Retient les mots du premier langage qui ne sont pas dans le second. L’ordre des opérandes compte.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(d.difference(e).accepts("aa"))
```

**Sortie**

```text
True
```

### 049 · `Automate.is_included_in(other)`

Teste si la différence est vide. Une intersection est toujours incluse dans chacun de ses opérandes.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(d.intersection(e).is_included_in(d))
```

**Sortie**

```text
True
```

### 050 · `Automate.is_equivalent(other)`

Vérifie les deux inclusions. Le nombre d’états peut différer. Une comparaison entre alphabets différents déclenche ValueError.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.is_equivalent(f.minimize()))
```

**Sortie**

```text
True
```

### 051 · `Automate.is_disjoint_from(other)`

Décide si l’intersection est vide. Un langage et son complément n’ont aucun mot commun.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_disjoint_from(d.complement()))
```

**Sortie**

```text
True
```

### 052 · `Automate.counterexample(other)`

Renvoie un plus court mot qui distingue les deux langages, ou None en cas d’égalité. Ici, le témoin est le jeton go. Les lettres g puis o donnent un autre mot.

```python
from automata_extensions.regex import Symbol, EMPTY
alphabet = {"g", "o", "go"}
d = Symbol("go").to_dfa(alphabet)
w = d.counterexample(EMPTY.to_dfa(alphabet))
print(w, d.accepts(["go"]), d.accepts(["g", "o"]))
```

**Sortie**

```text
('go',) True False
```

### 053 · `Automate.is_universal()`

Teste si tous les mots de l’alphabet sont acceptés, mot vide compris.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_universal(), d.union(d.complement()).is_universal())
```

**Sortie**

```text
False True
```

### 054 · `Automate.isomorphism_to(other)`

Construit une bijection préservant le départ, les états finaux et les arcs étiquetés. Renvoie None en cas d’échec.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
m = d.isomorphism_to(d.renamed())
print(m["1"], len(m))
```

**Sortie**

```text
q0 3
```

### 055 · `Automate.is_isomorphic_to(other)`

Compare les structures à renommage près. Le DFA minimal équivalent a ici moins d’états, donc aucun isomorphisme n’existe.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.is_isomorphic_to(f.minimize()))
```

**Sortie**

```text
False
```

### 056 · `ExtendedDFA.is_prefix_closed()`

Vérifie si chaque préfixe d’un mot accepté est accepté. Le préfixe vide du mot a suffit à invalider la propriété ici.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.is_prefix_closed())
```

**Sortie**

```text
False
```

### 057 · `ExtendedDFA.prefix_closed_sublanguage()`

Extrait le plus grand sous-langage fermé par préfixes. Lorsque le départ n’est pas final, ce sous-langage est vide.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.prefix_closed_sublanguage().is_empty())
```

**Sortie**

```text
True
```


<a id="chapitre-06"></a>

## 06 · Combiner et décaler

### 058 · `ExtendedNFA.union(other)`

L’union à partir d’un NFA crée un départ commun et deux arcs ε. Les états des deux opérandes sont distingués par des étiquettes.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
d = course_automata()["fig_3_1_a"]
print(n.union(d).accepts("aa"))
```

**Sortie**

```text
True
```

### 059 · `Automate.concatenation(other)`

Relie chaque état final du premier automate au départ du second par ε. Ici, la coupure a puis ab convient.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(d.concatenation(e).accepts("aab"))
```

**Sortie**

```text
True
```

### 060 · `Automate.kleene_star()`

Autorise zéro ou plusieurs répétitions. Le nouveau départ est final, même lorsque le langage de départ est vide.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
k = d.kleene_star()
print([k.accepts(w) for w in ("", "aa", "b")])
```

**Sortie**

```text
[True, True, False]
```

### 061 · `Automate.reverse()`

Le renversement natif inverse les arcs. Un nouveau départ rejoint les anciens états finaux par ε. Le résultat est un NFA.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
print(e.reverse().accepts("ba"), e.accepts("ab"))
```

**Sortie**

```text
True True
```

### 062 · `Automate.shuffle(other)`

Entrelace deux mots en préservant l’ordre interne de chacun. Pour aba, on peut prendre le dernier a dans d et ab dans e.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(d.shuffle(e).accepts("aba"))
```

**Sortie**

```text
True
```

### 063 · `ExtendedDFA.left_quotient_word(word)`

Le quotient à gauche par w reconnaît les suffixes u tels que wu est accepté. Le nouveau départ est atteint après w.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.left_quotient_word("a").accepts(""))
```

**Sortie**

```text
True
```

### 064 · `ExtendedDFA.right_quotient_word(word)`

Le quotient à droite par w accepte u si uw appartient au langage. Ici aucun mot accepté ne finit par b.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.right_quotient_word("b").is_empty())
```

**Sortie**

```text
True
```

### 065 · `ExtendedNFA.left_quotient_word(word)`

Pour un NFA, le nouveau départ est relié par ε aux états atteints après la lecture du préfixe.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.left_quotient_word("a").accepts("b"), n.accepts("ab"))
```

**Sortie**

```text
True True
```

### 066 · `ExtendedNFA.right_quotient_word(word)`

Utilise le miroir du langage et le quotient à gauche par le suffixe inversé. Le résultat reste un NFA.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.right_quotient_word("b").accepts("a"), n.accepts("ab"))
```

**Sortie**

```text
True True
```


<a id="chapitre-07"></a>

## 07 · Minimiser un automate

### 067 · `ExtendedDFA.pair_table()`

Associe à chaque paire la longueur d’un plus court témoin. None indique une paire équivalente et 0 signifie que le mot vide distingue les états.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
t = f.pair_table()
print(t[frozenset("04")], t[frozenset("03")])
```

**Sortie**

```text
None 0
```

### 068 · `ExtendedDFA.distinguishable_states()`

Renvoie toutes les paires distinguables du DFA complété. La paire 0 et 4 pourra être fusionnée.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(frozenset("04") in f.distinguishable_states())
```

**Sortie**

```text
False
```

### 069 · `ExtendedDFA.pair_table_str(show_round=False)`

Produit la table triangulaire sous forme de texte. Un tiret indique une paire équivalente. Par défaut, x remplace le numéro du tour.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.pair_table_str(show_round=True))
```

**Sortie**

```text
  0 1 2 3
1 1
2 1 -
3 0 0 0
4 - 1 1 0
```

### 070 · `ExtendedDFA.print_pair_table(show_round=False)`

Imprime directement la table et renvoie None. Utiliser pair_table_str pour récupérer le texte sans l’afficher.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
f.print_pair_table()
```

**Sortie**

```text
  0 1 2 3
1 x
2 x -
3 x x x
4 - x x x
```

### 071 · `ExtendedDFA.distinguishing_word(p, q)`

Reconstruit un plus court mot qui sépare deux états. None signifie qu’aucun mot ne convient.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.distinguishing_word("0", "1"))
```

**Sortie**

```text
b
```

### 072 · `ExtendedDFA.equivalence_classes()`

Regroupe les états ayant les mêmes continuations acceptantes. Chaque classe donnera un seul état après minimisation de la partie accessible.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print([sorted(c) for c in f.equivalence_classes()])
```

**Sortie**

```text
[['0', '4'], ['1', '2'], ['3']]
```

### 073 · `ExtendedDFA.is_minimal()`

Exige un DFA complet, accessible et sans paire d’états distincts équivalents.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(f.is_minimal(), f.minimize().is_minimal())
```

**Sortie**

```text
False True
```

### 074 · `ExtendedDFA.minimize(keep_original_names=False)`

Complète le DFA puis appelle minify de la bibliothèque. Les états du minimum sont les classes ou, sur demande, leurs représentants.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
a = f.minimize(keep_original_names=True)
print(sorted(a.states), a.is_equivalent(f))
```

**Sortie**

```text
['0', '1', '3'] True
```

### 075 · `Automate.brzozowski_minimize()`

Renverse et déterminise deux fois. Le coût peut être exponentiel. Le résultat est ici isomorphe au minimum calculé par minify.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
a = f.brzozowski_minimize()
print(len(a.states), a.is_isomorphic_to(f.minimize()))
```

**Sortie**

```text
3 True
```

### 076 · `ExtendedDFA.myhill_nerode_classes()`

Associe à chaque mot représentant une classe les états correspondants du DFA complété. Le mot vide représente la classe du départ.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
c = f.myhill_nerode_classes()
print(sorted(c[""]))
```

**Sortie**

```text
['0', '4']
```

### 077 · `ExtendedDFA.residual_words()`

Donne un plus court préfixe par état résiduel. Les égalités de longueur sont départagées dans l’ordre des lettres.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
print(sorted(f.residual_words().items()))
```

**Sortie**

```text
[('q0', ''), ('q1', 'b'), ('q2', 'bb')]
```

### 078 · `ExtendedDFA.residual_automaton()`

Construit un DFA minimal dont les états sont les langages résiduels. Leurs noms suivent un parcours en largeur à partir de q0.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
a = f.residual_automaton()
print(sorted(a.states), a.is_equivalent(f))
```

**Sortie**

```text
['q0', 'q1', 'q2'] True
```


<a id="chapitre-08"></a>

## 08 · Transformer et composer

### 079 · `Automate.is_morphism_to(other, state_map, strict=False)`

Contrôle que la fonction totale préserve le départ, les arcs et les états finaux. Le mode strict exige aussi la réciproque pour la finalité.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
h = {q: q for q in d.states}
print(d.is_morphism_to(d, h, strict=True))
```

**Sortie**

```text
True
```

### 080 · `Automate.quotient_by(state_map)`

Fusionne les états ayant la même image. Le résultat est un NFA. Une fusion arbitraire peut changer le langage, contrairement à celle illustrée ici.

```python
from automata_extensions.examples import course_automata
f = course_automata()["table_6_1_a"]
h = dict(zip("01234", "ABBCA"))
a = f.quotient_by(h)
print(sorted(a.states), a.is_equivalent(f))
```

**Sortie**

```text
['A', 'B', 'C'] True
```

### 081 · `Automate.project(symbol_map)`

Applique un dictionnaire de lettres. None efface une lettre en la remplaçant par ε. Les lettres non mentionnées sont conservées.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
p = d.project({"a": "x", "b": None})
print(sorted(p.input_symbols), p.accepts("xx"))
```

**Sortie**

```text
['x'] True
```

### 082 · `Automate.relabel(mapping)`

Renomme tous les états selon une application injective. Une collision déclenche ValueError.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
a = d.relabel({"1": "A", "2": "B", "3": "C"})
print(a.initial_state, a.is_isomorphic_to(d))
```

**Sortie**

```text
A True
```

### 083 · `Automate.renamed(prefix='q')`

Attribue des noms numérotés dans l’ordre du parcours en largeur. Les états inaccessibles viennent ensuite.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(sorted(d.renamed(prefix="s").states))
```

**Sortie**

```text
['s0', 's1', 's2']
```

### 084 · `ExtendedDFA.syntactic_monoid()`

Minimise le DFA, puis engendre ses transformations par les lettres. Ici, lire trois a ramène chaque état à son point de départ.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(len(m), list(m))
```

**Sortie**

```text
3 ['', 'a', 'aa']
```

### 085 · `SyntacticMonoid(alphabet, states, generators, elements)`

Objet construit par syntactic_monoid(). Ses éléments sont des transformations représentées par des mots courts. Le tuple states fixe leur ordre d’application.

```python
from automata_extensions.fa.dfa_mixins import SyntacticMonoid
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(isinstance(m, SyntacticMonoid), len(m.states))
```

**Sortie**

```text
True 3
```

### 086 · `SyntacticMonoid.words()`

Énumère les représentants par longueur puis ordre lexicographique. Le mot vide représente la transformation identité.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.words())
```

**Sortie**

```text
['', 'a', 'aa']
```

### 087 · `SyntacticMonoid.transformation(word)`

Calcule les indices des états images après lecture du mot à partir de chacun des états du DFA minimal.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.transformation("a"), m.transformation("aaa"))
```

**Sortie**

```text
(1, 2, 0) (0, 1, 2)
```

### 088 · `SyntacticMonoid.multiply(u, v)`

Compose les actions de deux mots dans l’ordre de lecture. Le résultat est le représentant de la transformation du mot concaténé.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(repr(m.multiply("a", "aa")))
```

**Sortie**

```text
''
```

### 089 · `SyntacticMonoid.table()`

Construit la table de Cayley. Les lignes et les colonnes suivent le même ordre que words().

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.table())
```

**Sortie**

```text
[['', 'a', 'aa'], ['a', 'aa', ''], ['aa', '', 'a']]
```

### 090 · `SyntacticMonoid.idempotents()`

Liste les représentants qui donnent le même élément après multiplication par eux-mêmes.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.idempotents())
```

**Sortie**

```text
['']
```

### 091 · `SyntacticMonoid.is_commutative()`

Vérifie que permuter les facteurs ne change aucun produit. Le compteur modulo trois satisfait cette condition.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.is_commutative())
```

**Sortie**

```text
True
```

### 092 · `SyntacticMonoid.is_aperiodic()`

Vérifie que les puissances de chaque élément finissent par se stabiliser. Ici, la lettre a engendre un cycle de période trois.

```python
from automata_extensions.examples import course_automata
e = course_automata()["fig_3_1_d"]
m = e.syntactic_monoid()
print(m.is_aperiodic())
```

**Sortie**

```text
False
```


<a id="chapitre-09"></a>

## 09 · Services des NFA

### 093 · `ExtendedNFA.minimize(keep_original_names=False)`

Déterminise avant de minimiser. Le résultat est un DFA complet et minimal.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.minimize().is_minimal())
```

**Sortie**

```text
True
```

### 094 · `ExtendedNFA.syntactic_monoid()`

Calcule les transformations du DFA minimal associé au langage du NFA.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(len(n.syntactic_monoid()))
```

**Sortie**

```text
32
```

### 095 · `ExtendedNFA.residual_automaton()`

Construit le DFA des quotients gauches après déterminisation.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.residual_automaton().is_equivalent(n))
```

**Sortie**

```text
True
```

### 096 · `ExtendedNFA.residual_words()`

Associe les noms des résiduels à leurs préfixes les plus courts.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(sorted(n.residual_words().items()))
```

**Sortie**

```text
[('q0', ''), ('q1', 'a'), ('q2', 'b'), ('q3', 'aa'), ('q4', 'ab'), ('q5', 'aab')]
```

### 097 · `ExtendedNFA.myhill_nerode_classes()`

Les valeurs sont des classes de sous-ensembles issus de la déterminisation. Les clés sont des mots.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(sorted(n.myhill_nerode_classes()))
```

**Sortie**

```text
['', 'a', 'aa', 'aab', 'ab', 'b']
```

### 098 · `ExtendedNFA.is_prefix_closed()`

Teste la fermeture par préfixes du langage grâce au DFA équivalent.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.is_prefix_closed())
```

**Sortie**

```text
True
```

### 099 · `ExtendedNFA.prefix_closed_sublanguage()`

Construit le plus grand sous-langage fermé par préfixes sous forme de DFA.

```python
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
print(n.prefix_closed_sublanguage().is_prefix_closed())
```

**Sortie**

```text
True
```


<a id="chapitre-10"></a>

## 10 · Expressions rationnelles

### 100 · `Regex`

Type de base des arbres d’expressions. Utiliser le parseur ou un constructeur de nœud. str donne une écriture réutilisable et repr une représentation de diagnostic.

```python
from automata_extensions import Regex, parse_regex
r = parse_regex("ab*")
print(isinstance(r, Regex), str(r), repr(r))
```

**Sortie**

```text
True ab* Regex('ab*')
```

### 101 · `parse_regex(text)`

Lit une expression et la normalise. Les parenthèses vides notent ε, le caractère ∅ désigne le langage vide. Les espaces non protégés sont ignorés.

```python
from automata_extensions.regex import parse_regex
r = parse_regex("a(b|c)*")
print(r.accepts("abcb"), r.accepts(""))
```

**Sortie**

```text
True False
```

### 102 · `parse(text)`

Alias court de parse_regex dans le module regex. Les opérateurs postfixés *, + et ? portent sur le facteur précédent.

```python
from automata_extensions.regex import parse
print(parse("a?").accepts(""))
```

**Sortie**

```text
True
```

### 103 · `RegexSyntaxError`

Signale une syntaxe invalide, par exemple une parenthèse non refermée ou un opérateur sans opérande.

```python
from automata_extensions.regex import parse_regex, RegexSyntaxError
try:
    parse_regex("(a")
except RegexSyntaxError as exc:
    print(str(exc))
```

**Sortie**

```text
missing ')' at position 2
```

### 104 · `Regex.nullable()`

Teste si le mot vide appartient au langage. Après lecture de abb, le résiduel accepte ε.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.nullable(), r.derivative_word("abb").nullable())
```

**Sortie**

```text
False True
```

### 105 · `Regex.derivative(symbol)`

Calcule le quotient à gauche par une lettre. Les suffixes possibles incluent bb après lecture de a.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.derivative("a"))
```

**Sortie**

```text
(a|b)*abb|bb
```

### 106 · `Regex.derivative_word(word)`

Applique une dérivée par symbole du mot, dans l’ordre de lecture. Renvoie une nouvelle expression.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.derivative_word("abb"))
```

**Sortie**

```text
((a|b)*abb)?
```

### 107 · `Regex.accepts(word)`

Décide l’appartenance en testant la nullabilité de la dérivée par le mot entier.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.accepts("aabb"), r.accepts("abba"))
```

**Sortie**

```text
True False
```

### 108 · `Regex.symbols()`

Recense les lettres qui apparaissent dans l’arbre. Les opérateurs et ε ne sont pas des lettres.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(sorted(r.symbols()))
```

**Sortie**

```text
['a', 'b']
```

### 109 · `Regex.size()`

Compte les nœuds de l’arbre. Cette mesure structurelle diffère de la longueur du texte imprimé.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.size())
```

**Sortie**

```text
8
```

### 110 · `Regex.simplify()`

Reconstruit la forme normalisée en éliminant les éléments neutres et les unions répétées. Le parseur effectue déjà ces simplifications.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.simplify() == r)
```

**Sortie**

```text
True
```

### 111 · `Regex.union(other)`

Accepte les mots de l’une ou l’autre expression. L’opérateur Python de barre verticale est un raccourci.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
s = parse_regex("b")
print(r.union(s).accepts("b"), (r | s).accepts("abb"))
```

**Sortie**

```text
True True
```

### 112 · `Regex.concat(other)`

Ajoute un facteur à droite. Ici les mots reconnus se terminent par abba.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.concat(parse_regex("a")).accepts("abba"))
```

**Sortie**

```text
True
```

### 113 · `Regex.star()`

Construit l’étoile de Kleene de l’expression entière. Zéro répétition donne toujours le mot vide.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(r.star().accepts(""))
```

**Sortie**

```text
True
```

### 114 · `Regex.all_derivatives(input_symbols=None)`

Explore les dérivées distinctes jusqu’à stabilisation. L’alphabet fourni doit contenir toutes les lettres de l’expression.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
print(len(r.all_derivatives()))
```

**Sortie**

```text
4
```

### 115 · `Regex.to_dfa(input_symbols=None)`

Construit directement le DFA des dérivées. Les états finaux correspondent aux expressions nullables. Le résultat n’est pas nécessairement minimal.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
a = r.to_dfa()
print(len(a.states), a.accepts("babb"))
```

**Sortie**

```text
4 True
```

### 116 · `Regex.to_nfa(input_symbols=None)`

Transforme l’arbre en ε-NFA de Thompson. Chaque opérateur combine les fragments associés à ses arguments.

```python
from automata_extensions import parse_regex
r = parse_regex("(a|b)*abb")
n = r.to_nfa()
print(n.is_equivalent(r.to_dfa()))
```

**Sortie**

```text
True
```

### 117 · `ExtendedNFA.from_regex(regex, input_symbols=None)`

Le texte de syntaxe commune passe par la bibliothèque. Un objet Regex utilise les fragments de Thompson. L’alphabet doit couvrir les lettres.

```python
from automata_extensions import ExtendedNFA
n = ExtendedNFA.from_regex("a*b", input_symbols={"a", "b"})
print(n.accepts("aab"), n.accepts("aa"))
```

**Sortie**

```text
True False
```


<a id="chapitre-11"></a>

## 11 · Construire un arbre de regex

### 118 · `union(*regexes)`

Fusionne les alternatives, supprime les doublons et le langage vide, puis ordonne les termes.

```python
from automata_extensions.regex import union
from automata_extensions import parse_regex
a = parse_regex("a")
b = parse_regex("b")
print(union(a, b, a))
```

**Sortie**

```text
a|b
```

### 119 · `concat(*regexes)`

Aplatit les concaténations et retire les facteurs ε. Un seul facteur vide ∅ annule le produit.

```python
from automata_extensions.regex import concat
from automata_extensions import parse_regex
a = parse_regex("a")
b = parse_regex("b")
print(concat(a, b, a))
```

**Sortie**

```text
aba
```

### 120 · `star(r)`

Évite les étoiles imbriquées. L’étoile du langage vide vaut ε.

```python
from automata_extensions.regex import star
from automata_extensions import parse_regex
a = parse_regex("a")
print(star(star(a)))
```

**Sortie**

```text
a*
```

### 121 · `plus(r)`

Construit une ou plusieurs répétitions de r sous la forme r suivi de son étoile.

```python
from automata_extensions.regex import plus
from automata_extensions import parse_regex
a = parse_regex("a")
print(plus(a).accepts(""), plus(a).accepts("aa"))
```

**Sortie**

```text
False True
```

### 122 · `optional(r)`

Ajoute ε aux possibilités. La chaîne vide ou une occurrence de r est admise.

```python
from automata_extensions.regex import optional
from automata_extensions import parse_regex
a = parse_regex("a")
print(optional(a).accepts(""))
```

**Sortie**

```text
True
```

### 123 · `Empty()`

Langage vide ∅. Aucune lettre et aucun mot ne sont acceptés. La constante EMPTY en fournit une instance. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Empty
x = Empty()
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
False ∅ [] 1
```

### 124 · `Epsilon()`

Langage réduit à ε. Seul le mot vide est accepté. La constante EPS en fournit une instance. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Epsilon
x = Epsilon()
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
True ∅ [] 1
```

### 125 · `Symbol(char)`

Feuille qui reconnaît une lettre. Sa dérivée par cette lettre est ε et toute autre lettre donne ∅. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Symbol
x = Symbol("a")
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
False () ['a'] 1
```

### 126 · `Union(parts)`

Nœud de choix entre plusieurs expressions. Préférer union pour aplatir et dédupliquer automatiquement les possibilités. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Union, Symbol
x = Union((Symbol("a"), Symbol("b")))
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
False () ['a', 'b'] 3
```

### 127 · `Concat(parts)`

Nœud de concaténation. L’ordre des facteurs compte. Préférer concat pour appliquer les identités usuelles. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Concat, Symbol
x = Concat((Symbol("a"), Symbol("b")))
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
False b ['a', 'b'] 3
```

### 128 · `Star(inner)`

Nœud répétant son argument zéro ou plusieurs fois. Préférer star pour obtenir une forme simplifiée. Le bloc donne nullabilité, dérivée par a, alphabet trié et taille.

```python
from automata_extensions.regex import Star, Symbol
x = Star(Symbol("a"))
print(x.nullable(), x.derivative("a"), sorted(x.symbols()), x.size())
```

**Sortie**

```text
True a* ['a'] 2
```


<a id="chapitre-12"></a>

## 12 · Élimination et équations

### 129 · `Automate.to_generalized()`

Ajoute deux extrémités reliées aux anciens états de départ et de fin par ε. Chaque étiquette interne devient une expression rationnelle.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = d.to_generalized()
print(z.initial, z.final, z.internal_states())
```

**Sortie**

```text
start end ['1', '2', '3']
```

### 130 · `Automate.elimination_steps(order=None)`

Conserve la situation initiale puis une étape par état supprimé. Un ordre explicite doit être une permutation des états de départ.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
steps = d.elimination_steps()
print([len(z.internal_states()) for z in steps])
```

**Sortie**

```text
[3, 2, 1, 0]
```

### 131 · `Automate.to_regex(order=None)`

Par défaut, passe par GNFA pour les lettres et chiffres. Un ordre explicite ou des symboles spéciaux utilisent les arbres de l’extension.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.to_regex())
```

**Sortie**

```text
aa*
```

### 132 · `Automate.to_regex_optimum(max_orders=720)`

Compare le résultat par défaut aux ordres essayés. Le choix dépend de la taille de l’arbre puis de la longueur du texte, sans garantie globale.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.to_regex_optimum(max_orders=6))
```

**Sortie**

```text
aa*
```

### 133 · `Automate.equation_system()`

Associe une variable à chaque état. Les départs d’arcs donnent les coefficients et chaque état final ajoute le terme ε.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
s = d.equation_system()
print(s.equation("1"))
```

**Sortie**

```text
X_1 = aX_2 | bX_3
```

### 134 · `Automate.to_regex_arden(order=None)`

Résout le système par substitution et lemme d’Arden. La variable de l’état initial est résolue en dernier.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.to_regex_arden())
```

**Sortie**

```text
aa*
```

### 135 · `Automate.to_regex_arden_optimum(max_orders=720)`

Essaie différents ordres des variables autres que le départ. Le résultat est la plus petite expression rencontrée par cette recherche.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.to_regex_arden_optimum(max_orders=6))
```

**Sortie**

```text
aa*
```

### 136 · `GeneralizedAutomaton(states, initial, final, labels)`

Représentation de travail pour l’élimination. Le dictionnaire labels associe des paires d’états à des objets Regex. Une paire absente désigne ∅.

```python
from automata_extensions import GeneralizedAutomaton, parse_regex
z = GeneralizedAutomaton({"i", "f"}, "i", "f",
                         {("i", "f"): parse_regex("a*")})
print(str(z), z.regex())
```

**Sortie**

```text
i -[a*]-> f a*
```

### 137 · `GeneralizedAutomaton.from_fa(fa)`

Normalise un DFA ou un NFA. Le nouveau départ n’a aucune entrée et la nouvelle sortie aucun arc sortant.

```python
from automata_extensions import GeneralizedAutomaton
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = GeneralizedAutomaton.from_fa(d)
print(len(z.states))
```

**Sortie**

```text
5
```

### 138 · `GeneralizedAutomaton.internal_states()`

Dresse la liste triée des états que l’on peut encore supprimer. Les deux extrémités sont exclues.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = d.to_generalized()
print(z.internal_states())
```

**Sortie**

```text
['1', '2', '3']
```

### 139 · `GeneralizedAutomaton.eliminate(state)`

Pour un passage par q, combine l’entrée, l’étoile de la boucle et la sortie. L’état doit être interne.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = d.to_generalized()
print(z.eliminate("2").internal_states())
```

**Sortie**

```text
['1', '3']
```

### 140 · `GeneralizedAutomaton.eliminate_all(order=None)`

Sans argument, supprime tous les états internes par ordre trié. Avec order, élimine uniquement les états listés. Renvoie encore un automate généralisé.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = d.to_generalized()
print(z.eliminate_all().internal_states())
```

**Sortie**

```text
[]
```

### 141 · `GeneralizedAutomaton.regex()`

Lit l’étiquette finale. Tout état interne encore présent provoque ValueError.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
z = d.to_generalized()
print(z.eliminate_all().regex())
```

**Sortie**

```text
aa*
```

### 142 · `arden(a, b)`

Résout X = AX ∪ B. La plus petite solution est A*B. Elle est unique lorsque A ne contient pas ε.

```python
from automata_extensions.equations import arden
from automata_extensions import parse_regex
a, b = parse_regex("a"), parse_regex("b")
print(arden(a, b))
```

**Sortie**

```text
a*b
```

### 143 · `EquationSystem(variables, initial, coefficients, constants)`

Les coefficients sont rangés par variable source puis cible. Les constantes absentes valent ∅. Ici, une seule équation décrit les mots de la forme a*b.

```python
from automata_extensions import EquationSystem, parse_regex
a, b = parse_regex("a"), parse_regex("b")
s = EquationSystem({"X"}, "X", {"X": {"X": a}}, {"X": b})
print(str(s), s.solve().regex)
```

**Sortie**

```text
X_X = aX_X | b a*b
```

### 144 · `EquationSystem.from_fa(fa)`

Traduit chaque arc en coefficient du système et conserve la variable initiale à résoudre.

```python
from automata_extensions import EquationSystem
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
s = EquationSystem.from_fa(d)
print(sorted(s.variables), s.initial)
```

**Sortie**

```text
['1', '2', '3'] 1
```

### 145 · `EquationSystem.equation(variable)`

Affiche une seule équation. Les parenthèses vides indiquent ici la possibilité de terminer le mot à cet état.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
s = d.equation_system()
print(s.equation("2"))
```

**Sortie**

```text
X_2 = aX_2 | bX_3 | ()
```

### 146 · `EquationSystem.solve(order=None)`

Résout les variables non initiales dans l’ordre demandé. Le résultat contient l’expression et un journal de calcul.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
s = d.equation_system()
solution = s.solve(order=["3", "2"])
print(solution.regex, bool(solution.steps))
```

**Sortie**

```text
aa* True
```

### 147 · `ArdenSolution(regex, steps)`

Paire figée renvoyée par solve. Le champ regex porte la solution. steps conserve les lignes du raisonnement dans l’ordre.

```python
from automata_extensions.equations import ArdenSolution
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
s = d.equation_system()
x = s.solve()
print(isinstance(x, ArdenSolution), x.regex)
```

**Sortie**

```text
True aa*
```


<a id="chapitre-13"></a>

## 13 · Grammaires et dérivations

### 148 · `Rule(lhs, rhs)`

Production avec un non-terminal à gauche et un tuple à droite. Le tuple vide représente une production ε.

```python
from automata_extensions.grammar import Rule
print(Rule("S", ("a", "S")), Rule("S", ()))
```

**Sortie**

```text
S -> aS S -> ε
```

### 149 · `Grammar(nonterminals, terminals, rules, start)`

Les ensembles de terminaux et de non-terminaux doivent être disjoints. L’axiome doit faire partie des non-terminaux.

```python
from automata_extensions.grammar import Grammar, Rule
g = Grammar({"S"}, {"a"}, [Rule("S", ("a",))], "S")
print(str(g), repr(g), g.accepts("a"), g.accepts(""))
```

**Sortie**

```text
S -> a Grammar(start='S', rules=1) True False
```

### 150 · `Grammar.from_string(text, start=None)`

Écrire un groupe par ligne et séparer les alternatives par une barre verticale. Pour des jetons longs, séparer tous les symboles par des espaces.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> if S | go")
print(g.accepts(["if", "go"]))
```

**Sortie**

```text
True
```

### 151 · `Grammar.is_right_linear()`

Vérifie que chaque partie droite contient au plus un non-terminal et que celui-ci est placé à la fin.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.is_right_linear())
```

**Sortie**

```text
True
```

### 152 · `Grammar.is_left_linear()`

Vérifie la même contrainte en début de production. La règle S vers aS empêche ici la linéarité gauche.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.is_left_linear())
```

**Sortie**

```text
False
```

### 153 · `Grammar.is_regular()`

Teste si toute la grammaire est linéaire du même côté. Ce test porte sur les règles écrites et non sur toutes les grammaires équivalentes.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.is_regular())
```

**Sortie**

```text
True
```

### 154 · `Grammar.mirror()`

Inverse les parties droites. Le miroir de aab est baa et appartient au langage obtenu.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.mirror().accepts("baa"))
```

**Sortie**

```text
True
```

### 155 · `Grammar.to_nfa()`

Convertit les règles régulières en arcs. Une grammaire non régulière provoque ValueError.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.to_nfa().accepts("aab"))
```

**Sortie**

```text
True
```

### 156 · `Grammar.accepts(word)`

Vérifie l’existence d’un arbre de dérivation. Les entrées peuvent aussi être des séquences de jetons.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(g.accepts("aab"), g.accepts("aba"))
```

**Sortie**

```text
True False
```

### 157 · `Grammar.parse(word)`

Construit un arbre par analyse ascendante et renvoie None en cas d’échec. En présence d’ambiguïté, un seul arbre est fourni.

```python
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
t = g.parse("aab")
print(t.word(), g.parse("aba"))
```

**Sortie**

```text
aab None
```

### 158 · `Automate.to_grammar()`

Transforme les états en non-terminaux et les arcs en productions linéaires à droite. Chaque état final donne une règle ε.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
g = d.to_grammar()
print(g.is_right_linear(), g.accepts("aa"))
```

**Sortie**

```text
True True
```

### 159 · `Automate.to_left_grammar()`

Construit une grammaire équivalente à gauche en inversant le rôle des extrémités de chaque transition.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
g = d.to_left_grammar()
print(g.is_left_linear(), g.accepts("aa"))
```

**Sortie**

```text
True True
```

### 160 · `Automate.derivation_tree(word)`

Dérive le mot dans la grammaire de l’automate. Un mot refusé déclenche ValueError.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.derivation_tree("aa").sequence())
```

**Sortie**

```text
1 => a2 => aa2 => aa
```

### 161 · `ExtendedNFA.from_grammar(grammar)`

Construit un NFA à partir d’une instance de Grammar régulière.

```python
from automata_extensions import ExtendedNFA
from automata_extensions import Grammar
g = Grammar.from_string("S -> aS | b")
print(ExtendedNFA.from_grammar(g).accepts("aab"))
```

**Sortie**

```text
True
```

### 162 · `ExtendedNFA.from_grammar_string(text)`

Combine l’analyse des règles textuelles et la construction du NFA.

```python
from automata_extensions import ExtendedNFA
n = ExtendedNFA.from_grammar_string("S -> aS | b")
print(n.accepts("b"), n.accepts("aa"))
```

**Sortie**

```text
True False
```


<a id="chapitre-14"></a>

## 14 · Explorer un arbre

### 163 · `ParseTree(symbol, children=(), terminal=False, rule=None)`

Chaque nœud contient un symbole et ses enfants. Un nœud terminal est une feuille. Pour les arbres de grammaire, utiliser parse afin de conserver les règles.

```python
from automata_extensions import ParseTree
leaf = ParseTree("a", terminal=True)
print(leaf.word(), leaf.height())
```

**Sortie**

```text
a 0
```

### 164 · `ParseTree.tokens()`

Lit de gauche à droite les feuilles terminales et renvoie un tuple. Une production ε n’ajoute aucun jeton.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.tokens())
```

**Sortie**

```text
('a', 'a', 'b', 'b')
```

### 165 · `ParseTree.word()`

Assemble les jetons. Les jetons de plusieurs caractères sont séparés par des espaces.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.word())
```

**Sortie**

```text
aabb
```

### 166 · `ParseTree.height()`

Mesure en nombre d’arêtes le plus long chemin de la racine à une feuille. Une feuille isolée a pour hauteur zéro.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.height())
```

**Sortie**

```text
2
```

### 167 · `ParseTree.size()`

Compte tous les nœuds, y compris les non-terminaux développés par ε.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.size())
```

**Sortie**

```text
7
```

### 168 · `ParseTree.leftmost_derivation()`

Développe à chaque étape le non-terminal le plus à gauche. Le résultat est une Derivation.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.leftmost_derivation().sequence())
```

**Sortie**

```text
S => aSb => aaSbb => aabb
```

### 169 · `ParseTree.rightmost_derivation()`

Développe d’abord le non-terminal le plus à droite. Sur un même arbre, le mot final reste identique.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.rightmost_derivation().word())
```

**Sortie**

```text
aabb
```

### 170 · `ParseTree.sequence()`

Raccourci textuel pour la suite des formes sententielles de la dérivation gauche.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.sequence())
```

**Sortie**

```text
S => aSb => aaSbb => aabb
```

### 171 · `ParseTree.to_bracket()`

Sérialise la structure en crochets. Le symbole ε rend une production vide visible.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.to_bracket())
```

**Sortie**

```text
[S [a] [S [a] [S [ε]] [b]] [b]]
```

### 172 · `ParseTree.draw()`

Dessine l’arborescence dans le terminal avec des traits Unicode. Aucun moteur graphique n’est requis.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
assert str(t) == t.draw()
print(t.draw())
```

**Sortie**

```text
S
├── a
├── S
│   ├── a
│   ├── S
│   │   └── ε
│   └── b
└── b
```

### 173 · `ParseTree.to_dot()`

Génère le code DOT de l’arbre. On peut le transmettre à Graphviz pour changer le format de sortie.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print("digraph" in t.to_dot())
```

**Sortie**

```text
True
```

### 174 · `ParseTree.to_svg()`

Produit un SVG autonome en Python avec des formes distinctes pour terminaux et non-terminaux.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print("<svg" in t.to_svg())
```

**Sortie**

```text
True
```

### 175 · `ParseTree.draw_to_file(path, prog='dot')`

Écrit le dessin dans le fichier indiqué. L’extension fixe le format. Sans le programme demandé, seul le SVG dispose d’un moteur de secours.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
print(t.draw_to_file("arbre.svg"))
```

**Sortie**

```text
arbre.svg
```

### 176 · `Derivation(forms, rules)`

Conserve les formes successives et les règles appliquées. len compte les applications de règles, sans inclure la forme initiale.

```python
from automata_extensions.grammar import Derivation
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
u = t.leftmost_derivation()
print(isinstance(u, Derivation), len(u), len(u.forms))
```

**Sortie**

```text
True 3 4
```

### 177 · `Derivation.word()`

Extrait le mot terminal de la dernière forme. Pour ε, le résultat Python est la chaîne vide.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
u = t.leftmost_derivation()
print(u.word())
```

**Sortie**

```text
aabb
```

### 178 · `Derivation.sequence()`

Relie toutes les formes de la dérivation par des flèches textuelles. str donne la même suite.

```python
from automata_extensions import Grammar
t = Grammar.from_string("S -> aSb | ε").parse("aabb")
u = t.leftmost_derivation()
print(str(u) == u.sequence(), u.sequence())
```

**Sortie**

```text
True S => aSb => aaSbb => aabb
```


<a id="chapitre-15"></a>

## 15 · Exporter et présenter

### 179 · `Automate.dot()`

Construit une chaîne DOT. Les arcs parallèles d’une même paire de sommets sont regroupés.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.dot().splitlines()[0])
```

**Sortie**

```text
digraph automaton {
```

### 180 · `Automate.graph()`

Renvoie une source DOT prête pour le paquet Python graphviz. Installer ce paquet séparément pour exécuter ce bloc.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(type(d.graph()).__name__)
```

**Sortie**

```text
Source
```

### 181 · `Automate.svg(path=None, engine='auto')`

Renvoie le texte et écrit aussi le SVG si path est fourni. Le mode auto choisit Graphviz si disponible. builtin impose le moteur Python.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print("<svg" in d.svg(engine="builtin"))
```

**Sortie**

```text
True
```

### 182 · `Automate.png(path=None)`

Nécessite le programme dot. Sans chemin, renvoie les octets PNG. Avec un chemin, crée le fichier et renvoie son nom.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.png("automate.png"))
```

**Sortie**

```text
automate.png
```

### 183 · `Automate.pdf(path=None)`

Nécessite dot. Exporte uniquement le dessin de cet automate en PDF. Sans chemin, renvoie les octets du document.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(d.pdf("automate.pdf"))
```

**Sortie**

```text
automate.pdf
```

### 184 · `Automate.tikz()`

Renvoie un environnement TikZ intégrable dans un document LaTeX. La compilation requiert les bibliothèques TikZ indiquées par latex().

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print("tikzpicture" in d.tikz())
```

**Sortie**

```text
True
```

### 185 · `Automate.latex()`

Construit un fichier source complet de classe standalone. Écrire la chaîne dans un fichier .tex avant compilation par pdflatex.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print("documentclass" in d.latex())
```

**Sortie**

```text
True
```

### 186 · `Automate.animate(word, path=None)`

Crée une page HTML autonome affichant les configurations successives. Ouvrir lecture.html dans un navigateur. La chaîne HTML est aussi renvoyée.

```python
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
page = d.animate("ab", path="lecture.html")
print("<script" in page)
```

**Sortie**

```text
True
```


<a id="chapitre-16"></a>

## 16 · Outils de construction

### 187 · `state_key(state)`

Construit une clé de tri comparable pour des états hétérogènes. Éviter de dépendre de sa représentation interne.

```python
from automata_extensions.utils import state_key
print(state_key("A"))
```

**Sortie**

```text
(1, 'A')
```

### 188 · `sorted_states(states)`

Ordonne une collection d’états avec state_key et renvoie une liste.

```python
from automata_extensions.utils import sorted_states
print(sorted_states({"B", 2, "A"}))
```

**Sortie**

```text
[2, 'A', 'B']
```

### 189 · `state_label(state)`

Produit un libellé lisible et ordonné pour une classe ou un sous-ensemble.

```python
from automata_extensions.utils import state_label
print(state_label(frozenset({"p", "q"})))
```

**Sortie**

```text
{p,q}
```

### 190 · `symbol_label(symbol)`

Affiche la chaîne vide comme ε sans changer la représentation des transitions.

```python
from automata_extensions.utils import symbol_label
print(symbol_label(""))
```

**Sortie**

```text
ε
```

### 191 · `fresh_state(taken, base='sink')`

Cherche un nom libre en ajoutant un suffixe à la base si nécessaire.

```python
from automata_extensions.utils import fresh_state
print(fresh_state({"sink", "sink1"}))
```

**Sortie**

```text
sink_1
```

### 192 · `target_set(value)`

Normalise les cibles d’un NFA en frozenset. Un nom textuel reste un seul état, quel que soit son nombre de lettres.

```python
from automata_extensions.utils import target_set
print(sorted(target_set("fin")))
```

**Sortie**

```text
['fin']
```

### 193 · `to_symbols(word)`

Convertit un mot en tuple. Une chaîne se lit caractère par caractère. Une liste conserve les jetons longs.

```python
from automata_extensions.utils import to_symbols
print(to_symbols(["if", "go"]))
```

**Sortie**

```text
('if', 'go')
```

### 194 · `make_dfa(states, input_symbols, transitions, initial_state, final_states)`

Fabrique un ExtendedDFA à partir des états et du dictionnaire de transitions. L’absence de certaines lettres active le mode partiel.

```python
from automata_extensions.utils import make_dfa
d = make_dfa({0}, {"a"}, {0: {}}, 0, {0})
print(d.allow_partial, d.accepts(""))
```

**Sortie**

```text
True True
```

### 195 · `make_nfa(states, input_symbols, transitions, initial_state, final_states)`

Complète les lignes absentes de la table et normalise les ensembles de cibles.

```python
from automata_extensions.utils import make_nfa
n = make_nfa({0, 1}, {"a"}, {0: {"a": {1}}}, 0, {1})
print(n.accepts("a"))
```

**Sortie**

```text
True
```

### 196 · `nfa_from_edges(states, input_symbols, edges, initial_state, final_states)`

Regroupe les triplets source, lettre et destination par source puis par lettre. La chaîne vide désigne ε.

```python
from automata_extensions.utils import nfa_from_edges
n = nfa_from_edges({0, 1}, {"a"}, [(0, "", 1)], 0, {1})
print(n.accepts(""))
```

**Sortie**

```text
True
```

### 197 · `ensure_extended(fa)`

Adapte un DFA ou un NFA natif à son type étendu. Une instance déjà étendue est réutilisée.

```python
from automata_extensions.utils import ensure_extended
from automata.fa.dfa import DFA
d = DFA(states={0}, input_symbols={"a"}, transitions={0: {"a": 0}},
        initial_state=0, final_states={0})
print(ensure_extended(d).accepts("a"))
```

**Sortie**

```text
True
```


<a id="chapitre-17"></a>

## 17 · Fonctions auxiliaires

### 198 · `explore(starts, adjacency)`

Calcule la fermeture accessible depuis plusieurs sources dans un dictionnaire de successeurs.

```python
from automata_extensions.fa.fa_mixins.accessibility import explore
print(sorted(explore(["a"], {"a": ("b",), "b": ()})))
```

**Sortie**

```text
['a', 'b']
```

### 199 · `contains_cycle(adjacency, roots)`

Détecte un cycle par coloration depuis les racines indiquées. Chaque cible doit posséder sa propre ligne.

```python
from automata_extensions.fa.fa_mixins.cycle import contains_cycle
print(contains_cycle({0: (1,), 1: (1,)}, [0]))
```

**Sortie**

```text
True
```

### 200 · `tarjan_components(adjacency)`

Partitionne un graphe donné sous forme de listes d’adjacence avec la variante itérative de Tarjan.

```python
from automata_extensions.fa.fa_mixins.scc import tarjan_components
print([sorted(c) for c in tarjan_components({0: (1,), 1: (0,)})])
```

**Sortie**

```text
[[0, 1]]
```

### 201 · `reverse_determinize(fa)`

Construit directement le DFA du miroir sans introduire de départ artificiel dans les sous-ensembles.

```python
from automata_extensions.fa.fa_mixins.brzozowski import reverse_determinize
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(reverse_determinize(d).accepts("aa"))
```

**Sortie**

```text
True
```

### 202 · `check_order(states, order)`

Matérialise l’ordre et le compare aux états attendus. Un oubli ou un doublon déclenche ValueError.

```python
from automata_extensions.fa.fa_mixins.regex import check_order
print(check_order({"a", "b"}, ["b", "a"]))
```

**Sortie**

```text
['b', 'a']
```

### 203 · `require_same_alphabet(a, b)`

Revient sans valeur si les alphabets sont égaux. Sinon, lève ValueError avant tout produit.

```python
from automata_extensions.fa.fa_mixins.relations import require_same_alphabet
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
e = course_automata()["fig_3_1_d"]
print(require_same_alphabet(d, e) is None)
```

**Sortie**

```text
True
```

### 204 · `thompson(regex, edges, counter)`

Ajoute les arcs du fragment dans la liste edges. Le compteur partagé fournit des noms frais. Le résultat donne les deux extrémités.

```python
from automata_extensions.fa.nfa_mixins.thompson import thompson
from automata_extensions import parse_regex
edges, counter = [], [0]
ends = thompson(parse_regex("a"), edges, counter)
print(ends, edges)
```

**Sortie**

```text
('t0', 't1') [('t0', 'a', 't1')]
```

### 205 · `grouped_edges(fa)`

Regroupe par paire d’états les étiquettes triées. La boucle du puits porte deux lettres.

```python
from automata_extensions.utils.layout import grouped_edges
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(grouped_edges(d)[("3", "3")])
```

**Sortie**

```text
['a', 'b']
```

### 206 · `layered_layout(fa, dx=130, dy=95, margin=70)`

Renvoie positions, largeur, hauteur et numéros de colonnes. La distance au départ fixe la colonne et les marges sont en pixels.

```python
from automata_extensions.utils.layout import layered_layout
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print(layered_layout(d)[3]["1"])
```

**Sortie**

```text
0
```

### 207 · `render_svg(fa)`

Trace en Python un dessin SVG autonome. Les identifiants de nœuds sont utilisés par l’animation.

```python
from automata_extensions.utils.layout import render_svg
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
print("<svg" in render_svg(d))
```

**Sortie**

```text
True
```


<a id="chapitre-18"></a>

## 18 · Architecture des mixins

### 208 · `AnalyseMixin`

Regroupe la simulation et les algorithmes de graphe.

```python
from automata_extensions.fa.fa_mixins import AnalyseMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, AnalyseMixin)
print(d.trim().is_trim())
```

**Sortie**

```text
True
```

### 209 · `ConversionMixin`

Regroupe les transformations et les relations entre langages.

```python
from automata_extensions.fa.fa_mixins import ConversionMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ConversionMixin)
print(d.reverse().accepts("a"))
```

**Sortie**

```text
True
```

### 210 · `GraphMixin`

Donne une vue commune des arcs et des voisins.

```python
from automata_extensions.fa.fa_mixins.graph import GraphMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, GraphMixin)
print(sorted(d.successors_graph("1")))
```

**Sortie**

```text
['2', '3']
```

### 211 · `AccessibilityMixin`

Calcule les fermetures accessibles et coaccessibles.

```python
from automata_extensions.fa.fa_mixins.accessibility import AccessibilityMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, AccessibilityMixin)
print(d.is_accessible("2"))
```

**Sortie**

```text
True
```

### 212 · `TraversalMixin`

Partage les parcours itératifs et récursifs.

```python
from automata_extensions.fa.fa_mixins.traversal import TraversalMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, TraversalMixin)
print(d.bfs())
```

**Sortie**

```text
['1', '2', '3']
```

### 213 · `CycleMixin`

Rassemble cycles et décisions de finitude.

```python
from automata_extensions.fa.fa_mixins.cycle import CycleMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, CycleMixin)
print(d.has_cycle())
```

**Sortie**

```text
True
```

### 214 · `SCCMixin`

Décompose un graphe en composantes fortement connexes.

```python
from automata_extensions.fa.fa_mixins.scc import SCCMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, SCCMixin)
print(d.is_strongly_connected())
```

**Sortie**

```text
False
```

### 215 · `SubautomatonMixin`

Restreint le domaine des transitions.

```python
from automata_extensions.fa.fa_mixins.subautomaton import SubautomatonMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, SubautomatonMixin)
print(d.induced_subautomaton({"1"}).is_empty())
```

**Sortie**

```text
True
```

### 216 · `WordMixin`

Suit les configurations actives lors de la lecture.

```python
from automata_extensions.fa.fa_mixins.word import WordMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, WordMixin)
print(d.run("a").accepted)
```

**Sortie**

```text
True
```

### 217 · `DeterminismMixin`

Détecte le non-déterminisme sur les arcs.

```python
from automata_extensions.fa.fa_mixins.determinism import DeterminismMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, DeterminismMixin)
print(n.is_deterministic())
```

**Sortie**

```text
False
```

### 218 · `EpsilonMixin`

Implémente fermetures et suppression des transitions ε.

```python
from automata_extensions.fa.fa_mixins.epsilon import EpsilonMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, EpsilonMixin)
print(sorted(n.epsilon_closure("0")))
```

**Sortie**

```text
['0', '3']
```

### 219 · `ReverseMixin`

Inverse le sens des parcours acceptants.

```python
from automata_extensions.fa.fa_mixins.reverse import ReverseMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ReverseMixin)
print(d.reverse().accepts("a"))
```

**Sortie**

```text
True
```

### 220 · `LanguageOperationsMixin`

Construit les opérations rationnelles par fragments de NFA.

```python
import automata_extensions.fa.fa_mixins.language_operations as mix
LanguageOperationsMixin = mix.LanguageOperationsMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, LanguageOperationsMixin)
print(d.kleene_star().accepts(""))
```

**Sortie**

```text
True
```

### 221 · `RelationsMixin`

Décide les relations entre langages par produit.

```python
from automata_extensions.fa.fa_mixins.relations import RelationsMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, RelationsMixin)
print(d.is_included_in(d))
```

**Sortie**

```text
True
```

### 222 · `IsomorphismMixin`

Cherche une bijection structurelle.

```python
from automata_extensions.fa.fa_mixins.isomorphism import IsomorphismMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, IsomorphismMixin)
print(d.is_isomorphic_to(d))
```

**Sortie**

```text
True
```

### 223 · `MorphismMixin`

Applique des renommages ou des projections.

```python
from automata_extensions.fa.fa_mixins.morphism import MorphismMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, MorphismMixin)
print(d.renamed().initial_state)
```

**Sortie**

```text
q0
```

### 224 · `QuotientMixin`

Construit des quotients à valeurs NFA.

```python
from automata_extensions.fa.fa_mixins.quotient_fa import QuotientMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, QuotientMixin)
print(n.left_quotient_word("a").accepts("b"))
```

**Sortie**

```text
True
```

### 225 · `RegexMixin`

Élimine les états d’un automate généralisé.

```python
from automata_extensions.fa.fa_mixins.regex import RegexMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, RegexMixin)
print(d.to_regex())
```

**Sortie**

```text
aa*
```

### 226 · `ArdenMixin`

Traduit l’automate en système d’équations.

```python
from automata_extensions.fa.fa_mixins.regex_arden import ArdenMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ArdenMixin)
print(d.to_regex_arden())
```

**Sortie**

```text
aa*
```

### 227 · `RegexOptimumMixin`

Compare les expressions obtenues selon plusieurs ordres.

```python
from automata_extensions.fa.fa_mixins.regex_optimum import RegexOptimumMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, RegexOptimumMixin)
print(d.to_regex_optimum())
```

**Sortie**

```text
aa*
```

### 228 · `BrzozowskiMixin`

Combine miroir et déterminisation.

```python
from automata_extensions.fa.fa_mixins.brzozowski import BrzozowskiMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, BrzozowskiMixin)
print(d.brzozowski_minimize().is_minimal())
```

**Sortie**

```text
True
```

### 229 · `GrammarMixin`

Relie automates, productions et dérivations.

```python
from automata_extensions.fa.fa_mixins.grammar_fa import GrammarMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, GrammarMixin)
print(d.to_grammar().is_regular())
```

**Sortie**

```text
True
```

### 230 · `VisualisationMixin`

Fournit les dessins et les animations.

```python
from automata_extensions.fa.fa_mixins.visualisation import VisualisationMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, VisualisationMixin)
print("digraph" in d.dot())
```

**Sortie**

```text
True
```

### 231 · `CompletenessMixin`

Détecte les transitions absentes et crée un puits au besoin.

```python
from automata_extensions.fa.dfa_mixins.completeness import CompletenessMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, CompletenessMixin)
print(d.is_complete())
```

**Sortie**

```text
True
```

### 232 · `ComplementMixin`

Spécialise le complément des DFA.

```python
from automata_extensions.fa.dfa_mixins.complement import ComplementMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ComplementMixin)
print(d.complement().accepts(""))
```

**Sortie**

```text
True
```

### 233 · `MinimizationMixin`

Marque les paires et fusionne les états équivalents.

```python
from automata_extensions.fa.dfa_mixins.minimization import MinimizationMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, MinimizationMixin)
print(d.is_minimal())
```

**Sortie**

```text
True
```

### 234 · `ProductMixin`

Explore le produit de deux DFA à la demande.

```python
from automata_extensions.fa.dfa_mixins.product import ProductMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ProductMixin)
print(d.intersection(d).accepts("a"))
```

**Sortie**

```text
True
```

### 235 · `PrefixMixin`

Analyse la fermeture par préfixes.

```python
from automata_extensions.fa.dfa_mixins.prefix import PrefixMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, PrefixMixin)
print(d.is_prefix_closed())
```

**Sortie**

```text
False
```

### 236 · `DFAQuotientMixin`

Exploite l’unicité des transitions pour produire un DFA.

```python
from automata_extensions.fa.dfa_mixins.quotient_dfa import DFAQuotientMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, DFAQuotientMixin)
print(d.right_quotient_word("a").accepts(""))
```

**Sortie**

```text
True
```

### 237 · `ResidualMixin`

Nomme les résiduels à partir de mots représentants.

```python
from automata_extensions.fa.dfa_mixins.residual import ResidualMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, ResidualMixin)
print(len(d.residual_words()))
```

**Sortie**

```text
3
```

### 238 · `SyntacticMonoidMixin`

Énumère les transformations du DFA minimal.

```python
from automata_extensions.fa.dfa_mixins.syntactic_monoid import SyntacticMonoidMixin
from automata_extensions.examples import course_automata
d = course_automata()["fig_3_1_a"]
assert isinstance(d, SyntacticMonoidMixin)
print(len(d.syntactic_monoid()))
```

**Sortie**

```text
3
```

### 239 · `DeterminizationMixin`

Réalise la construction des sous-ensembles.

```python
from automata_extensions.fa.nfa_mixins.determinization import DeterminizationMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, DeterminizationMixin)
print(n.determinize().is_complete())
```

**Sortie**

```text
True
```

### 240 · `DeterminizedServicesMixin`

Délègue des calculs à un DFA déterminisé.

```python
from automata_extensions.fa.nfa_mixins.delegation import DeterminizedServicesMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, DeterminizedServicesMixin)
print(n.minimize().is_minimal())
```

**Sortie**

```text
True
```

### 241 · `GrammarNFAMixin`

Ajoute des constructeurs à partir de règles régulières.

```python
from automata_extensions.fa.nfa_mixins.grammar_nfa import GrammarNFAMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, GrammarNFAMixin)
print(type(n).from_grammar_string("S->a").accepts("a"))
```

**Sortie**

```text
True
```

### 242 · `ThompsonMixin`

Construit des NFA à partir d’arbres de regex.

```python
from automata_extensions.fa.nfa_mixins.thompson import ThompsonMixin
from automata_extensions.examples import course_automata
n = course_automata()["fig_8_1_a"]
assert isinstance(n, ThompsonMixin)
print(type(n).from_regex("a*").accepts("aa"))
```

**Sortie**

```text
True
```
