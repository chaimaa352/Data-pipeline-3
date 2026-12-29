-- Indice des prix : variation mensuelle et glissement annuel
SELECT replace(o.indicateur, 'IPC_', '') AS poste,
       o.mois,
       o.valeur AS indice,
       round(100 * (o.valeur / m.valeur - 1), 2) AS variation_mensuelle,
       round(100 * (o.valeur / a.valeur - 1), 1) AS glissement_annuel,
       list_sort(list_distinct([o.lot, m.lot, a.lot])) AS lots
FROM travail.observations AS o
LEFT JOIN travail.observations AS m
  ON m.indicateur = o.indicateur AND m.pays = o.pays AND m.mois = o.mois - INTERVAL 1 MONTH
LEFT JOIN travail.observations AS a
  ON a.indicateur = o.indicateur AND a.pays = o.pays AND a.mois = o.mois - INTERVAL 12 MONTH
WHERE o.famille = 'IPC'