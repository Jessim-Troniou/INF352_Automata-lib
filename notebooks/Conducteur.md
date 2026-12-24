# De six états à trois · Conducteur de la vidéo INF352

[Notebook à exécuter](Demonstration.ipynb) · [Support hors ligne](Presentation.html) · [Manuel](../docs/Documentation.pdf)

**Durée indicative de 52 minutes.** Garder ces notes hors champ. Les numéros entre crochets correspondent aux cellules de code après une exécution complète depuis un noyau neuf. Pour chaque expérience, annoncer une prédiction, lancer le calcul avec **Maj + Entrée**, puis montrer la ligne qui permet de conclure.

## Avant la prise

- Suivre les [instructions d’installation](../README.md#démonstration-du-td-33). Tester `dot -V` pour présenter aussi les exports PNG et PDF.
- Dans JupyterLab, redémarrer le noyau et tout exécuter. Vérifier la dernière ligne de [41] et les quatre pas de l’animation [38]. Pour filmer, redémarrer le noyau et effacer les sorties. Repartir du début.
- Agrandir la police jusqu’à pouvoir lire les étiquettes des arcs. Fermer les onglets privés, masquer la barre de favoris, les notifications et les chemins personnels. Capturer la fenêtre de JupyterLab et enregistrer un essai de 20 secondes. Réécouter la voix et vérifier que les tableaux tiennent dans l’image.
- Garder le fichier HTML ouvert dans une autre fenêtre pour retrouver rapidement un résultat. Le bouton **Masquer les résultats** permet de faire une prédiction avant d’ouvrir un encadré. Le code Python s’exécute dans JupyterLab.

## Ouverture

> Dans l’exercice 33, on me donne un automate à six états. Si je fusionne deux états, comment savoir si je risque de changer la réponse pour un mot très long ? Je vais utiliser mon extension d’automata-lib pour trouver les fusions possibles, puis vérifier le résultat de plusieurs façons.

## Repères pour l’enregistrement

| Début | Cellules | Action à l’écran et résultat à commenter |
|---|---|---|
| 00:00 | 01–05 | Présenter l’héritage et la version de la bibliothèque. Montrer les deux arcs qui partent de 1. Prédire la réponse sur `aa`. Le TD revient en 1 et refuse le mot. Le catalogue aboutit en 2 et l’accepte. Conserver les tables du TD pour la suite. |
| 05:00 | 06–09 | Sur la figure 3.1a, pointer l’état 3. On peut y entrer, mais on ne peut plus atteindre un état final. Montrer sa disparition après émondage. Comparer les parcours sur 8.1a. Une boucle ε seule ne produit aucun mot supplémentaire. |
| 10:00 | 10–14 | Montrer que les quatre états du premier automate sont distinguables. Dans la seconde table, suivre les trois tirets. Former A = {1, 5}, B = {2, 4}, C = {3, 6}. Faire le trajet A → B → A avec `10`. Comparer les classes du TD au raffinement de partitions natif. Vérifier ce minimum par Brzozowski. |
| 18:00 | 15–17 | Arrêter le curseur sur la transition manquante de `ab`. Ajouter le puits, puis montrer que le complément accepte ce mot. Revenir au TD. Comme `1` est refusé, seul ε subsiste dans le plus grand sous-langage fermé par préfixes. |
| 22:00 | 18–20 | Sur 8.1a, partir de {0, 3} et lire `a`. Expliquer pourquoi 2 rejoint {1, 4} gratuitement. Comparer suppression des transitions ε et déterminisation. Six sous-ensembles sur 32 sont accessibles, dont le puits vide. |
| 26:00 | 21–24 | Construire le bloc `10`, son étoile et son miroir. Suivre la ligne `01`. Les deux étoiles partagent ε. Montrer le produit et les opérations ensemblistes. Pour les quotients, faire compléter `1_` puis `_0`. |
| 32:00 | 25–29 | Relier les dérivées aux états A, B et C. Enlever C dans le graphe généralisé, puis retrouver l’équation X_A = 10 X_A ∪ {ε}. Montrer comment Arden donne `(10)*`. Comparer le premier ordre imposé A, B, C au meilleur ordre essayé. Les deux écritures décrivent le même langage. |
| 39:00 | 30–33 | Dériver `1010` avec la grammaire des blocs. Passer à la règle S → 1S0 ou ε. Suivre les feuilles de l’arbre de `1100` de gauche à droite. Même nombre de 0 et de 1, ordre différent. |
| 43:00 | 34–37 | Comparer ce qui reste à lire après ε, `1` et `0`. Expliquer la borne de trois états. Distinguer une fusion d’états de l’effacement d’une lettre. Dans le compteur modulo trois, pointer le produit de `a` et `aa`, qui agit comme ε. |
| 48:00 | 38–41 | Cliquer quatre fois sur **Next** pour suivre `1010`. Montrer le retour en A, le verdict et les formats exportés. Finir sur le tableau de comparaison, puis sur l’assertion qui vérifie les neuf constructions pour tous les mots. |

## Conclusion

> Les six états du TD décrivent trois situations. Soit je viens de finir un bloc et je peux m’arrêter, soit j’attends un zéro, soit aucune suite ne peut réparer le début du mot. Ces trois situations exigent trois états. Les neuf constructions retrouvent exactement le langage des répétitions de 10, mot vide compris.

**Si une question revient pendant la répétition**

- **Pourquoi trois états au minimum ?** Le suffixe vide sépare A de B et de C. Le suffixe `0` sépare B de C. Aucune paire ne peut donc être fusionnée.
- **Les six mots du dernier tableau suffisent-ils ?** Ils illustrent les décisions. L’appel à `is_equivalent` vérifie s’il existe un mot accepté par une seule des deux constructions.
- **Et les autres outils ?** Les cellules [42–44] prolongent la démonstration avec un GNFA, la feuille du langage vide, les expressions construites par le code et les jetons de plusieurs caractères. Les montrer en fin de séance ou après les chapitres 7 et 8 lors d’un second passage. Elles réutilisent des objets du notebook.

Après l’enregistrement, vérifier la lisibilité et le son au début, au milieu et à la fin. Utiliser le titre `NOM_Prenom` et conserver une copie de la vidéo pour le dépôt.
