"""Étape 1 : le contrat d'entrée (colonnes, types et clés attendus de l'amont)."""
import tomllib
from pathlib import Path


class ContractError(Exception):
    """L'amont ne respecte plus le contrat : on s'arrête avant tout calcul."""


def load_contract():
    return tomllib.loads(Path("contract.toml").read_text(encoding="utf-8"))


def check_columns(con, prefix, name, spec):
    """Les colonnes attendues sont là, avec le bon type."""
    try:
        found = {row[0]: row[1] for row in con.execute(f"DESCRIBE {prefix}{name}").fetchall()}
    except Exception:
        return [f"{name} : interface absente ou illisible"]
    problems = []
    for column, expected in spec["columns"].items():
        if column not in found:
            problems.append(f"{name}.{column} : colonne absente")
        elif found[column] != expected:
            problems.append(f"{name}.{column} : type {found[column]}, attendu {expected}")
    return problems


def check_key(con, prefix, name, spec):
    """La clé est remplie et unique, et l'interface n'est pas vide."""
    key = ", ".join(spec["key"])
    empty = " OR ".join(f"{column} IS NULL" for column in spec["key"])
    rows, distinct, nulls = con.execute(f"""
        SELECT count(*), count(DISTINCT ({key})), count(*) FILTER (WHERE {empty})
        FROM {prefix}{name}
    """).fetchone()
    problems = []
    if rows == 0:
        problems.append(f"{name} : aucune ligne")
    if nulls:
        problems.append(f"{name} : {nulls} ligne(s) sans clé complète")
    if distinct < rows:
        problems.append(f"{name} : {rows - distinct} ligne(s) en double sur la clé ({key})")
    return problems


def check(con, prefix="amont."):
    problems = []
    for name, spec in load_contract().items():
        found = check_columns(con, prefix, name, spec)
        problems += found or check_key(con, prefix, name, spec)
    if problems:
        raise ContractError(" ; ".join(problems))