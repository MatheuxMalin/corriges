# Pourcentages sans calculatrice — vérification des 15 exercices

Code de vérification de la vidéo Matheux Malin « Pourcentages sans calculatrice : exercices corrigés (3e, 2de,
1re) ». Lien de la vidéo : à ajouter à la publication.

Les exercices sont **originaux**, écrits pour la chaîne, en quatre blocs : prendre un pourcentage, coefficient
multiplicateur, évolutions successives, évolution réciproque. Aucun énoncé d'examen n'est repris.

## Fichiers

| Fichier | Rôle |
|---|---|
| `verif.py` | Énoncés des 15 exercices, calcul exact (`fractions`) de chaque réponse, des étapes dites dans la voix off et des erreurs fréquentes (le « piège », avec le résultat faux qu'il donne) |
| `test_verif.py` | Tests GIVEN / WHEN / THEN : chaque réponse est **recalculée autrement** (évolutions appliquées une à une en euros, opération inverse, aller-retour sur 100 €) |
| `preuves/exercices.json` | Sortie de `verif.py` : ce que la vidéo affiche et dit ; les cartes du montage lisent ce fichier |

## Lancer

Python 3.10 ou plus, bibliothèque standard uniquement :

```
python verif.py              # écrit preuves/exercices.json et affiche les 15 réponses
python -m unittest -v        # lance les tests
```

## Pourquoi `fractions` et pas des nombres à virgule

En Python, `0.1 + 0.2` ne vaut pas exactement `0.3` : les nombres à virgule sont stockés en binaire, de façon
approchée. Avec `fractions`, 0,7 × 0,8 vaut exactement 0,56, donc −44 % est un résultat exact, pas un arrondi.

## Avertissement

Ces exercices aident à réviser ; ils ne remplacent pas les cours de ton professeur.
