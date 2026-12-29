"""Étape 7.4 : ce que voit un lecteur (total faux, panne, bascule)."""
from pipeline.publish import AuditError, audit, publish
from pipeline.store import connect

con = connect()


def lire(c):
    return c.execute("SELECT valeur FROM publie.panier_total ORDER BY mois").fetchall()


print("Publié au départ       :", lire(con))

con.execute("UPDATE travail.panier_total SET valeur = valeur + 1")
try:
    audit(con)
except AuditError as e:
    print("1. Total faux          :", e)

try:
    publish(con, ["panier_total", "table_inconnue"])
except Exception as e:
    print("2. Panne au milieu     :", type(e).__name__)
print("   Publié après panne  :", lire(con))

lecteur = con.cursor()
con.execute("BEGIN")
con.execute("CREATE OR REPLACE TABLE publie.panier_total AS SELECT * FROM travail.panier_total")
print("3. Lecteur avant COMMIT:", lire(lecteur))
con.execute("COMMIT")
print("   Lecteur après COMMIT:", lire(lecteur))
con.close()