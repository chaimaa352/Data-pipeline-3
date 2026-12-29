"""Le test qui valide tout : l'incrémental et le recalcul complet donnent le même résultat."""
import sys
from pathlib import Path

from pipeline.graph import load_models
from pipeline.runner import run
from pipeline.store import connect

SCHEMA = "publie"
WITNESS = Path("var/temoin.duckdb")


def differences(con, name):
    """Les lignes présentes d'un seul côté, sans l'heure du calcul."""
    ours = f"SELECT * EXCLUDE (calcule_le) FROM {SCHEMA}.{name}"
    full = f"SELECT * EXCLUDE (calcule_le) FROM temoin.{SCHEMA}.{name}"
    return con.execute(f"SELECT count(*) FROM (({ours} EXCEPT {full}) UNION ALL ({full} EXCEPT {ours}))").fetchone()[0]


WITNESS.unlink(missing_ok=True)
run("full", database=WITNESS)
con = connect()
con.execute(f"ATTACH '{WITNESS}' AS temoin (READ_ONLY)")
total = 0
for name, model in load_models().items():
    if model["materialisation"] in ("vue", "instantane"):
        continue
    n = differences(con, name)
    total += n
    print(f"{name:<26} {'identique' if n == 0 else f'{n} ligne(s) différente(s)'}")
print("Incrémental = recalcul complet" if total == 0 else "ÉCART : une correction ou un rejeu s'est perdu en route")
sys.exit(1 if total else 0)