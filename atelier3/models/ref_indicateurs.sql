-- Le référentiel des indicateurs présents
SELECT o.indicateur,
       any_value(o.famille) AS famille,
       coalesce(any_value(l.libelle), o.indicateur) AS libelle,
       any_value(o.unite) AS unite,
       min(o.mois) AS premier_mois,
       max(o.mois) AS dernier_mois,
       list_sort(list_distinct(list(o.lot))) AS lots
FROM travail.observations AS o
LEFT JOIN read_csv('reference/libelles.csv') AS l ON l.indicateur = o.indicateur
GROUP BY o.indicateur