-- Les chiffres clés du Maroc
(SELECT 'Inflation sur un an' AS chiffre, mois AS periode, glissement_annuel AS valeur, '%' AS unite, 'HCP' AS source, lots
 FROM travail.prix_mensuels WHERE poste = 'ENSEMBLE' AND glissement_annuel IS NOT NULL ORDER BY mois DESC LIMIT 1)
UNION ALL
(SELECT 'Indice des prix, moyenne annuelle', make_date(annee, 1, 1), indice_moyen, 'base 100 en 2017', 'HCP', lots
 FROM travail.prix_annuels WHERE poste = 'ENSEMBLE' ORDER BY annee DESC LIMIT 1)
UNION ALL
(SELECT concat('Cours moyen, ', devise), mois, cours_moyen, 'MAD', 'Bank Al-Maghrib', lots
 FROM travail.change_mensuel WHERE devise IN ('EUR', 'USD') QUALIFY mois = max(mois) OVER ())
UNION ALL
(SELECT 'Panier de devises du dirham', mois, valeur, 'MAD', 'Bank Al-Maghrib', lots
 FROM travail.panier_total ORDER BY mois DESC LIMIT 1)
UNION ALL
(SELECT r.libelle, d.mois, round(d.valeur, 1), d.unite, 'Banque mondiale', d.lots
 FROM travail.derniere_valeur AS d JOIN travail.ref_indicateurs AS r ON r.indicateur = d.indicateur
 WHERE d.pays = 'MAR' AND d.indicateur IN ('WB_NY.GDP.MKTP.KD.ZG', 'WB_SL.UEM.TOTL.ZS'))