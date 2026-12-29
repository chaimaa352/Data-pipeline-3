"""Les trois pipelines, de la source aux indicateurs : python chaine.py --from 2026-12-17 --to 2026-12-18"""
import argparse
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--from", dest="start", required=True)
parser.add_argument("--to", dest="end", required=True)
args = parser.parse_args()

STEPS = [
    ("1. Ingestion (atelier 1)", ["ingest.py", "--from", args.start, "--to", args.end], "../atelier1"),
    ("2. Préparation et qualité (atelier 2)", ["prepare.py"], "../atelier2"),
    ("3. Transformation (atelier 3)", ["transform.py", "--date", args.end], "."),
    ("4. Incrémental et recalcul complet : même résultat ?", ["verifier.py"], "."),
]
for title, command, folder in STEPS:
    print(f"\n{title}", flush=True)
    subprocess.run([sys.executable, *command], cwd=folder, check=True)
