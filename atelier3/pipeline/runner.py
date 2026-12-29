"""L'ossature du pipeline : contrat, plan, calcul, publication."""
from datetime import date

from pipeline.contract import check
from pipeline.graph import check_graph, load_models, order
from pipeline.lineage import code_versions, save_versions, stamp
from pipeline.materialize import materialize
from pipeline.publish import audit, publish
from pipeline.state import new_batches, touched_months
from pipeline.store import connect, exists

MONTHS = """SELECT DISTINCT split_part(indicator, '_', 1), date_trunc('month', period)::DATE
            FROM amont.interface_observations"""


def all_months(con):
    """Tous les mois connus de l'amont, famille par famille."""
    months = {}
    for family, month in con.execute(MONTHS).fetchall():
        months.setdefault(family, set()).add(month)
    return months


def shift(month, n):
    years, index = divmod(month.month - 1 + n, 12)
    return date(month.year + years, index + 1, 1)


def widen(model, months, known):
    """Les mois qui dépendent de ceux-ci : décalages, puis année entière si l'étape est annuelle."""
    wide = {shift(m, n) for m in months for n in model.get("decalages", [0])}
    if model.get("partition") == "annee":
        years = {m.year for m in wide}
        wide = {m for m in known if m.year in years}
    return wide & known


def plan(models, touched, known, start=None):
    """Les mois à recalculer pour chaque étape, en descendant le graphe."""
    todo = dict(start or {})
    for name in order(models):
        if name in todo or name == "observations":
            continue
        model, months = models[name], set()
        for parent in model["entrees"]:
            if parent == "observations":
                for family in model.get("familles", touched):
                    months.update(touched.get(family, set()))
            else:
                months.update(todo.get(parent, set()))
        todo[name] = widen(model, months, known)
    return todo


def in_period(months, start, end):
    return {m for m in months if (start is None or m >= start.replace(day=1)) and (end is None or m <= end)}


def run(mode="incremental", model=None, start=None, end=None, run_date=None, database=None):
    con = connect(database)
    check(con)
    models = load_models()
    check_graph(models)
    everything = all_months(con)
    batches, first = [], {}
    if mode == "full":
        touched = everything
    elif mode == "replay":
        touched = {} if model else {f: in_period(m, start, end) for f, m in everything.items()}
    else:
        batches = new_batches(con)
        touched = touched_months(con, batches)
    known = set().union(*everything.values(), *touched.values())
    complete = plan(models, everything, known)
    if model:
        first = {model: in_period(complete[model], start, end)}
    first.update({n: complete[n] for n in complete if not exists(con, "travail", n)})
    todo = plan(models, touched, known, first)
    versions = code_versions(models)
    results, computed = [], []
    for name in order(models):
        kind = models[name]["materialisation"]
        if kind not in ("vue", "instantane") and not todo[name]:
            results.append((name, kind, set(), None))
            continue
        sql = models[name]["sql"] if kind == "vue" else stamp(models[name]["sql"], versions[name])
        rows = materialize(con, models[name], sql, todo.get(name),
                           run_date or date.today(), mode == "full")
        results.append((name, kind, todo.get(name, set()), rows))
        if kind != "vue":
            computed.append(name)
    audit(con)
    save_versions(con, models, versions)
    publish(con, computed, keep_state=mode != "replay")
    con.close()
    return batches, results