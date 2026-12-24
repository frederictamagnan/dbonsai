from .config import projection
from .security import literal

def build(dialect, node, count, keys, mode, amount):
    ms = dialect == "mssql"

    def quote(col):
        return f"[{col}]" if ms else f'"{col}"'

    def value(v):
        return literal(v, dialect)

    table = ".".join(map(quote, node["table"].split(".")))
    cols = ", ".join(map(quote, projection(node))) or "*"
    top = f"TOP ({count}) " if ms else ""
    sql = f"SELECT {top}{cols} FROM {table}"
    if mode == "hybrid":
        spec = f"({amount} ROWS)" if ms else f"SYSTEM ({amount})"
        sql += " TABLESAMPLE " + spec
    conditions = []
    for col, v in node.get("filters", {}).items():
        op = "IS NULL" if v is None else "= " + value(v)
        conditions.append(f"{quote(col)} {op}")
    if keys is not None:
        names = list(map(quote, node["child_columns"]))
        if len(names) == 1:
            vals = ", ".join(value(k[0]) for k in keys)
            conditions.append(f"{names[0]} IN ({vals})")
        else:
            groups = []
            for row in keys:
                parts = [f"{c} = {value(v)}" for c, v in zip(names, row)]
                groups.append("(" + " AND ".join(parts) + ")")
            conditions.append("(" + " OR ".join(groups) + ")")
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    if mode != "first":
        sql += " ORDER BY " + ("NEWID()" if ms else "RANDOM()")
    return sql if ms else f"{sql} LIMIT {count}"
