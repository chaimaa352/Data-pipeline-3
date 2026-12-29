"""Étape 3 : cinq façons de stocker le résultat d'une étape."""
from pipeline.store import exists, transaction

PERIOD = {"mois": "mois", "annee": "year(mois)"}


def as_vue(con, model, sql):
    """Rien n'est stocké : le calcul est refait à chaque lecture."""
    con.execute(f"CREATE OR REPLACE VIEW travail.{model['nom']} AS {sql}")


def as_table(con, model, sql):
    """Tout est reconstruit à chaque passage."""
    con.execute(f"CREATE OR REPLACE TABLE travail.{model['nom']} AS {sql}")


def set_months(con, months):
    """Les mois à recalculer, dans une table temporaire."""
    con.execute("CREATE OR REPLACE TEMP TABLE mois_touches AS SELECT unnest(?::DATE[]) AS mois",
                [sorted(months)])


def create_empty(con, table, sql):
    con.execute(f"CREATE TABLE IF NOT EXISTS {table} AS SELECT * FROM ({sql}) LIMIT 0")


def as_partition(con, model, sql):
    """Les périodes touchées sont remplacées en entier."""
    table, column = f"travail.{model['nom']}", model["partition"]
    touched = f"{column} IN (SELECT {PERIOD[column]} FROM mois_touches)"
    create_empty(con, table, sql)
    with transaction(con):
        con.execute(f"DELETE FROM {table} WHERE {touched}")
        con.execute(f"INSERT INTO {table} BY NAME SELECT * FROM ({sql}) WHERE {touched}")


def as_fusion(con, model, sql):
    """Les lignes des clés touchées sont mises à jour, insérées ou retirées."""
    table, key = f"travail.{model['nom']}", ", ".join(model["cle"])
    source = f"travail.{model['entrees'][0]}"
    create_empty(con, table, sql)
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE cles_touchees AS
        SELECT {key} FROM {source} WHERE mois IN (SELECT mois FROM mois_touches)
        UNION
        SELECT {key} FROM {table} WHERE mois IN (SELECT mois FROM mois_touches)
    """)
    con.execute(f"""
        MERGE INTO {table} AS cible
        USING (SELECT * FROM ({sql}) WHERE ({key}) IN (SELECT ({key}) FROM cles_touchees)) AS nouveau
        USING ({key})
        WHEN MATCHED THEN UPDATE BY NAME
        WHEN NOT MATCHED THEN INSERT BY NAME
        WHEN NOT MATCHED BY SOURCE AND ({key}) IN (SELECT ({key}) FROM cles_touchees) THEN DELETE
    """)


def as_instantane(con, model, sql, run_date):
    """L'état du jour s'ajoute aux précédents ; relancé le même jour, il se remplace."""
    table = f"travail.{model['nom']}"
    dated = f"SELECT DATE '{run_date}' AS date_instantane, * FROM ({sql})"
    create_empty(con, table, dated)
    for column, kind, *_ in con.execute(f"DESCRIBE {dated}").fetchall():
        con.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {column} {kind}")
    with transaction(con):
        con.execute(f"DELETE FROM {table} WHERE date_instantane = DATE '{run_date}'")
        con.execute(f"INSERT INTO {table} BY NAME {dated}")


INCREMENTAL = {"partition": as_partition, "fusion": as_fusion}


def materialize(con, model, sql, months, run_date, full=False):
    """Applique la matérialisation déclarée et compte les lignes."""
    kind, name = model["materialisation"], model["nom"]
    if kind == "vue":
        as_vue(con, model, sql)
        return None
    if kind == "instantane":
        as_instantane(con, model, sql, run_date)
    elif kind == "table" or full or not exists(con, "travail", name):
        as_table(con, model, sql)
    else:
        set_months(con, months)
        INCREMENTAL[kind](con, model, sql)
    return con.execute(f"SELECT count(*) FROM travail.{name}").fetchone()[0]