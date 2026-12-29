-- Un cours par devise et par mois, en dirhams
SELECT replace(indicateur, 'FX_', '') AS devise,
       mois,
       round(avg(valeur), 4) AS cours_moyen,
       round(min(valeur), 4) AS cours_min,
       round(max(valeur), 4) AS cours_max,
       round(arg_max(valeur, jour), 4) AS cours_fin,
       count(*) AS nb_jours,
       list_sort(list_distinct(list(lot))) AS lots
FROM travail.observations
WHERE famille = 'FX'
GROUP BY indicateur, mois