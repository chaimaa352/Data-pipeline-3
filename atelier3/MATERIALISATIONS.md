# Atelier 3 : matérialisation des dix étapes

Réalisé par : HATTAB Chaimaa

| # | Étape | Matérialisation | Justification |
|---|---|---|---|
| 1 | `observations` | vue | Elle ne fait que renommer et typer les données, il est donc inutile d'en stocker une copie. |
| 2 | `change_mensuel` | partition par mois | Un nouveau cours ne modifie que son mois, qui est remplacé en entier. |
| 3 | `ref_indicateurs` | table | Ce petit référentiel résume tout l'historique, le reconstruire est simple et peu coûteux. |
| 4 | `prix_mensuels` | partition par mois, décalages 0, 1 et 12 | Un mois corrigé modifie aussi le mois suivant et le même mois de l'année suivante. |
| 5 | `derniere_valeur` | fusion sur (indicateur, pays) | On garde une ligne par clé, et seules les clés touchées sont mises à jour, ajoutées ou retirées. |
| 6 | `panier_detail` | partition par mois | La contribution de chaque devise ne dépend que des cours de son mois. |
| 7 | `prix_annuels` | partition par année | Une moyenne annuelle dépend de tous les mois de l'année, qui doit donc être recalculée en entier. |
| 8 | `panier_total` | partition par mois | Le total d'un mois est recalculé en même temps que son détail pour rester cohérent. |
| 9 | `chiffres_cles` | table | Ses sept lignes viennent de plusieurs étapes, tout reconstruire coûte presque rien. |
| 10 | `chiffres_cles_instantane` | instantané | Il conserve les chiffres tels qu'ils étaient à chaque date de passage, ce qu'un recalcul ne peut pas retrouver. |