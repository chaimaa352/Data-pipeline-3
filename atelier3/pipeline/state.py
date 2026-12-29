"""Étape 4 : ce que nous avons déjà pris en compte, et ce que l'amont a publié depuis."""
STATE = """
CREATE TABLE IF NOT EXISTS travail.etat_lots (lot VARCHAR PRIMARY KEY, publie_le TIMESTAMP);
CREATE TABLE IF NOT EXISTS travail.etat_mois (lot VARCHAR, famille VARCHAR, mois DATE, empreinte VARCHAR);
"""

CURRENT = """
SELECT batch_id AS lot, split_part(indicator, '_', 1) AS famille,
       date_trunc('month', period)::DATE AS mois,
       md5(string_agg(concat_ws(';', indicator, country, period, value, unit), ';'
                      ORDER BY indicator, country, period)) AS empreinte
FROM amont.interface_observations GROUP BY ALL
"""


def new_batches(con):
    """Les lots publiés, republiés ou retirés depuis notre dernier passage."""
    con.execute(STATE)
    return [row[0] for row in con.execute("""
        SELECT coalesce(b.batch_id, e.lot) AS lot
        FROM amont.interface_batches AS b
        FULL JOIN travail.etat_lots AS e ON e.lot = b.batch_id
        WHERE b.published_at IS DISTINCT FROM e.publie_le ORDER BY lot
    """).fetchall()]


def touched_months(con, batches):
    """Dans ces lots, les mois dont le contenu a vraiment changé."""
    touched = {}
    for family, month in con.execute(f"""
        SELECT DISTINCT famille, mois
        FROM (SELECT * FROM ({CURRENT}) WHERE lot IN (SELECT unnest(?::VARCHAR[]))) AS n
        FULL JOIN (SELECT * FROM travail.etat_mois WHERE lot IN (SELECT unnest(?::VARCHAR[]))) AS e
          USING (lot, famille, mois)
        WHERE n.empreinte IS DISTINCT FROM e.empreinte
    """, [batches, batches]).fetchall():
        touched.setdefault(family, set()).add(month)
    return touched


def save_state(con):
    """Retient ce que l'amont montre maintenant."""
    con.execute(STATE)
    con.execute("DELETE FROM travail.etat_lots")
    con.execute("INSERT INTO travail.etat_lots SELECT batch_id, published_at FROM amont.interface_batches")
    con.execute(f"CREATE OR REPLACE TABLE travail.etat_mois AS {CURRENT}")