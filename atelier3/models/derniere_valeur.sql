-- La valeur la plus récente de chaque indicateur et pays
SELECT indicateur,
       pays,
       max(jour) AS jour,
       max(mois) AS mois,
       arg_max(valeur, jour) AS valeur,
       arg_max(unite, jour) AS unite,
       arg_max(source, jour) AS source,
       [arg_max(lot, jour)] AS lots
FROM travail.observations
GROUP BY indicateur, pays