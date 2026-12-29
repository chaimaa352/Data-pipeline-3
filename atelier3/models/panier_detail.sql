-- La part de chaque devise dans la valeur du panier
SELECT p.devise,
       c.mois,
       p.poids,
       c.cours_moyen,
       round(p.poids * c.cours_moyen, 4) AS contribution,
       c.lots
FROM travail.change_mensuel AS c
JOIN read_csv('reference/panier.csv') AS p ON p.devise = c.devise