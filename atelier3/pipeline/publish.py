"""Étape 7 : publier d'un seul coup les tables qui vont ensemble, et l'état avec elles."""
from pipeline.state import save_state
from pipeline.store import transaction

CONTROLS = {
    "le total du panier est la somme de son détail": """
        SELECT count(*) FROM travail.panier_total AS t
        FULL JOIN (SELECT mois, round(sum(contribution), 4) AS somme FROM travail.panier_detail GROUP BY mois) AS d
        USING (mois)
        WHERE t.valeur IS DISTINCT FROM d.somme""",
    "les prix annuels couvrent tous les mois du détail": """
        SELECT count(*) FROM travail.prix_annuels AS t
        FULL JOIN (SELECT poste, year(mois) AS annee, count(*) AS mois_connus FROM travail.prix_mensuels GROUP BY ALL) AS d
        USING (poste, annee)
        WHERE t.nb_mois IS DISTINCT FROM d.mois_connus""",
}


class AuditError(Exception):
    """Les tables ne sont pas d'accord entre elles : rien n'est publié."""


def audit(con):
    broken = [name for name, sql in CONTROLS.items() if con.execute(sql).fetchone()[0] > 0]
    if broken:
        raise AuditError("contrôle non respecté : " + " ; ".join(broken))


def publish(con, names, keep_state=True):
    """Toutes les tables recalculées basculent au même instant ; en cas d'erreur, aucune."""
    with transaction(con):
        for name in names:
            con.execute(f"CREATE OR REPLACE TABLE publie.{name} AS SELECT * FROM travail.{name}")
        if keep_state:
            save_state(con)