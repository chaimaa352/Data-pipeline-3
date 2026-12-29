"""Étape 8 : le lignage. Chaque ligne porte ses lots et la version du code qui l'a calculée."""
import hashlib
from pathlib import Path

from pipeline.graph import order, parents

VERSIONS = """
CREATE TABLE IF NOT EXISTS publie.versions (
    version_code VARCHAR PRIMARY KEY, modele VARCHAR, regle VARCHAR, premiere_utilisation TIMESTAMP)
"""


def code_versions(models):
    """L'empreinte d'une étape : son SQL, ses fichiers de référence et les empreintes de ses entrées."""
    versions = {}
    for name in order(models):
        model = models[name]
        parts = [model["sql"]]
        parts += [Path(f).read_text(encoding="utf-8") for f in model.get("fichiers", [])]
        parts += [versions[p] for p in sorted(parents(models, name))]
        versions[name] = hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:12]
    return versions


def stamp(sql, version):
    """Ajoute à chaque ligne la version du code et l'heure du calcul."""
    return f"SELECT *, '{version}' AS version_code, localtimestamp AS calcule_le FROM (\n{sql}\n)"


def save_versions(con, models, versions):
    """Garde le texte de chaque règle utilisée."""
    con.execute(VERSIONS)
    for name, version in versions.items():
        con.execute("INSERT OR IGNORE INTO publie.versions VALUES (?, ?, ?, localtimestamp)",
                    [version, name, models[name]["sql"]])


def outdated(con, models, versions):
    """Les étapes dont des lignes viennent d'une autre version du code."""
    result = {}
    for name in order(models):
        if models[name]["materialisation"] in ("vue", "instantane"):
            continue
        old = con.execute(f"SELECT count(*) FROM publie.{name} WHERE version_code <> ?",
                          [versions[name]]).fetchone()[0]
        if old:
            result[name] = old
    return result