-- La valeur du panier : la somme de son détail
SELECT mois,
       round(sum(contribution), 4) AS valeur,
       count(*) AS nb_devises,
       list_sort(list_distinct(flatten(list(lots)))) AS lots
FROM travail.panier_detail
GROUP BY mois