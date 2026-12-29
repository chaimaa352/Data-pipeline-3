# Provenance des données de l'atelier 3

L'atelier 3 n'a pas de source propre : son entrée est la couche propre de l'atelier 2 (`..\atelier2\var\clean.duckdb`), lue à travers ses deux vues d'interface.

- `reference\panier.csv` : les poids du panier de cotation du dirham, 60 % d'euro et 40 % de dollar, en vigueur depuis avril 2015. La valeur du panier calculée dans l'atelier est une somme pondérée des cours moyens du mois : c'est un indicateur d'exercice, pas le cours officiel.
- `reference\libelles.csv` : les intitulés des divisions de l'indice des prix à la consommation, des devises et des séries de la Banque mondiale utilisées dans les ateliers précédents.

Les cours de change sont reconstitués (voir `atelier1\serveur\PROVENANCE.md`). Les révisions de l'indice de février 2026 déclarées à l'étape 5 sont inventées pour l'atelier.
