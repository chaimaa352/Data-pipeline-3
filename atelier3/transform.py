"""Lance le pipeline de transformation : python transform.py, avec --full, --replay ou --etat"""
import argparse
from datetime import date

from pipeline.graph import load_models
from pipeline.lineage import code_versions, outdated
from pipeline.runner import run
from pipeline.state import new_batches
from pipeline.store import connect


def periods(kind, months):
    if kind in ("vue", "instantane", "table"):
        return ""
    names = [f"{m:%Y-%m}" for m in sorted(months)]
    return ", ".join(names) if len(names) <= 6 else f"{len(names)} mois, de {names[0]} à {names[-1]}"


def show(name, kind, months, rows):
    if kind == "vue":
        print(f"{name:<26} {kind:<11} toujours à jour")
    elif rows is None:
        print(f"{name:<26} {kind:<11} rien à faire")
    else:
        print(f"{name:<26} {kind:<11} {rows:>5} lignes {periods(kind, months)}".rstrip())


def show_state():
    """Ce qui attend, sans rien calculer."""
    con = connect()
    models = load_models()
    print(f"Lots publiés par l'amont et pas encore pris en compte : {len(new_batches(con))}")
    old = outdated(con, models, code_versions(models))
    for name, rows in old.items():
        print(f"{name:<26} {rows} ligne(s) calculée(s) avec une autre version du code")
    if not old:
        print("Toutes les lignes publiées viennent de la version actuelle du code")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="recalcule tout, sauf les instantanés")
    parser.add_argument("--replay", action="store_true", help="rejoue une période ou une branche")
    parser.add_argument("--from", dest="start", type=date.fromisoformat)
    parser.add_argument("--to", dest="end", type=date.fromisoformat)
    parser.add_argument("--model", help="avec --replay : cette étape et celles qui en dépendent")
    parser.add_argument("--date", type=date.fromisoformat, help="la date du passage")
    parser.add_argument("--etat", action="store_true", help="ce qui attend, sans rien calculer")
    args = parser.parse_args()
    if args.etat:
        show_state()
        raise SystemExit
    mode = "full" if args.full else "replay" if args.replay else "incremental"
    batches, results = run(mode, args.model, args.start, args.end, args.date)
    if mode == "incremental":
        print(f"{len(batches)} lot(s) à prendre en compte")
    for r in results:
        show(*r)