"""D'où vient ce chiffre ? python lignage.py prix_annuels "poste = 'ENSEMBLE' AND annee = 2026" """
import sys

from pipeline.store import connect

name, where = sys.argv[1], sys.argv[2]
con = connect()
rows = con.execute(f"""
    SELECT r.version_code, r.calcule_le, v.regle, b.batch_id, b.source, b.published_at, b.rules_sha
    FROM (SELECT *, unnest(lots) AS lot FROM publie.{name} WHERE {where}) AS r
    JOIN publie.versions AS v USING (version_code)
    LEFT JOIN amont.interface_batches AS b ON b.batch_id = r.lot
    ORDER BY b.batch_id
""").fetchall()
if not rows:
    sys.exit("aucune ligne ne correspond")
print(f"Calculé le {rows[0][1]:%Y-%m-%d %H:%M:%S} avec la version {rows[0][0]} de models/{name}.sql :\n\n{rows[0][2]}\n")
print("À partir de ces lots de l'atelier 2 :")
for _, _, _, batch, source, published, rules in rows:
    print(f"  {batch:<20} {source:<10} publié le {published:%Y-%m-%d %H:%M:%S}, règles de qualité {rules}")
