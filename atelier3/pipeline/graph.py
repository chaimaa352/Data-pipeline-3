"""Étape 2 : le graphe de dépendances. L'ordre est déduit des entrées."""
import re
import tomllib
from graphlib import TopologicalSorter
from pathlib import Path


def load_models():
    models = tomllib.loads(Path("models.toml").read_text(encoding="utf-8"))
    for name, model in models.items():
        model["nom"] = name
        model["sql"] = Path(f"models/{name}.sql").read_text(encoding="utf-8").strip()
    return models


def parents(models, name):
    return [e for e in models[name]["entrees"] if not e.startswith("amont.")]


def order(models):
    """Une étape passe après toutes ses entrées ; un cycle est refusé."""
    return list(TopologicalSorter({name: parents(models, name) for name in models}).static_order())


def check_graph(models):
    """Chaque entrée déclarée existe, et chaque table lue par le SQL est déclarée."""
    problems = []
    for name, model in models.items():
        for parent in parents(models, name):
            if parent not in models:
                problems.append(f"{name} : entrée inconnue {parent}")
        read = set(re.findall(r"travail\.(\w+)", model["sql"]))
        for table in sorted(read - set(model["entrees"])):
            problems.append(f"{name} : lit {table} sans le déclarer")
    if problems:
        raise ValueError(" ; ".join(problems))