"""La base des indicateurs, avec la couche propre attachée en lecture seule."""
import tomllib
from contextlib import contextmanager
from pathlib import Path

import duckdb

CONFIG = tomllib.loads(Path("transform.toml").read_text(encoding="utf-8"))


def connect(database=None):
    out = Path(database or CONFIG["output"]["database"])
    out.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(out))
    con.execute(f"ATTACH '{CONFIG['input']['database']}' AS amont (READ_ONLY)")
    con.execute("CREATE SCHEMA IF NOT EXISTS travail")
    con.execute("CREATE SCHEMA IF NOT EXISTS publie")
    return con


@contextmanager
def transaction(con):
    """Tout ce qui est écrit dans le bloc est validé ensemble, ou pas du tout."""
    con.execute("BEGIN TRANSACTION")
    try:
        yield
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise


def exists(con, schema, name):
    return con.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_catalog = current_database() "
        "AND table_schema = ? AND table_name = ?", [schema, name]).fetchone()[0] > 0