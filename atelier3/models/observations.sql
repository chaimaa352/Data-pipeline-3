-- Renommer et typer : une ligne par observation propre
SELECT indicator AS indicateur,
       split_part(indicator, '_', 1) AS famille,
       country AS pays,
       period AS jour,
       date_trunc('month', period)::DATE AS mois,
       value AS valeur,
       unit AS unite,
       source,
       batch_id AS lot
FROM amont.interface_observations