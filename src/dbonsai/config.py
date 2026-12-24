from .security import name, positive, literal

def fields(obj, allowed):
    if not isinstance(obj, dict) or set(obj) - set(allowed):
        raise ValueError(f"Objet attendu avec champs parmi {allowed}")

def columns(cols):
    if not isinstance(cols, list) or not cols:
        raise ValueError("Liste non vide attendue")
    if len(set(map(name, cols))) != len(cols):
        raise ValueError("Colonne répétée")
    return cols

def projection(node):
    if "columns" not in node:
        return []
    cols = node["columns"] + node.get("child_columns", [])
    for child in node.get("children", []):
        cols.extend(child["parent_columns"])
    return list(dict.fromkeys(cols))

def validate(node, dialect, seen, root=False):
    base = {"table", "columns", "filters", "children"}
    fields(node, base | ({"sample_size"} if root else {"limit", "parent_columns", "child_columns"}))
    table = node["table"]
    if type(table) is not str or table.count(".") > 1:
        raise ValueError("Nom attendu : table ou schema.table")
    for part in table.split("."):
        name(part)
    if table.casefold() in seen:
        raise ValueError(f"Cycle ou table répétée : {table}")
    seen.add(table.casefold())
    if root:
        positive(node["sample_size"])
    else:
        positive(node.get("limit", 1))
        if len(columns(node["parent_columns"])) != len(columns(node["child_columns"])):
            raise ValueError("Dimensions incompatibles")
    if "columns" in node:
        columns(node["columns"])
    filters = node.get("filters", {})
    if not isinstance(filters, dict):
        raise ValueError("Objet filters attendu")
    for col, value in filters.items():
        name(col)
        if value is not None:
            literal(value, dialect)
    children = node.get("children", [])
    if not isinstance(children, list):
        raise ValueError("Liste children attendue")
    for child in children:
        validate(child, dialect, seen)

def prepare(config, dialect):
    fields(config, {"root", "settings"})
    opts = config.get("settings", {})
    fields(opts, {"batch_size", "max_rows_per_table", "sampling_strategy",
                  "random_sample", "oversampling_factor", "sample_percent"})
    size = positive(opts.get("batch_size", 100))
    cap = positive(opts.get("max_rows_per_table", 2000))
    enabled = opts.get("random_sample", True)
    if type(enabled) is not bool:
        raise ValueError("random_sample doit être booléen")
    default = "hybrid" if dialect == "mssql" else "random"
    mode = opts.get("sampling_strategy", default if enabled else "first")
    if mode not in ("first", "random", "hybrid"):
        raise ValueError("Stratégie inconnue")
    root = config["root"]
    validate(root, dialect, set(), True)
    limit = min(cap, root["sample_size"])
    amount = None
    if mode == "hybrid":
        if dialect == "sqlite":
            raise ValueError("SQLite ne supporte pas hybrid")
        if dialect == "mssql":
            amount = positive(limit * positive(opts.get("oversampling_factor", 100)))
        else:
            amount = opts["sample_percent"]
            if type(amount) not in (int, float) or not 0 < amount <= 100:
                raise ValueError("sample_percent doit être dans ]0, 100]")
    return root, size, cap, mode, limit, amount
