from typing import Callable
import pandas as pd
from .config import prepare
from .builder import build
from .security import checked

def sample(query: Callable[[str], pd.DataFrame], config: dict, dialect: str) -> dict:
    """Retourne les DataFrames par nom complet de table."""
    dialect = {"tsql": "mssql", "sqlserver": "mssql", "postgresql": "postgres"}.get(dialect, dialect)
    if dialect not in ("mssql", "postgres", "sqlite"):
        raise ValueError("Dialectes disponibles : mssql, postgres, sqlite")
    root, size, cap, mode, limit, amount = prepare(config, dialect)

    def fetch(node, count, keys=None, strategy="first", target=None):
        sql = build(dialect, node, count, keys, strategy, target)
        frame = query(checked(sql))
        if not isinstance(frame, pd.DataFrame) or len(frame) > count:
            raise ValueError("Résultat incompatible avec la requête")
        return frame

    def child_frame(node, parent):
        keys = parent[node["parent_columns"]].dropna().drop_duplicates()
        if keys.empty:
            return fetch(node, 0)
        remaining = min(cap, node.get("limit", cap))
        chunks = []
        for start in range(0, len(keys), size):
            batch = keys.iloc[start:start + size]
            rows = list(batch.itertuples(index=False, name=None))
            frame = fetch(node, remaining, rows)
            if not frame.empty:
                chunks.append(frame)
            remaining -= len(frame)
            if remaining == 0:
                break
        return pd.concat(chunks, ignore_index=True) if chunks else frame

    def visit(node, frame):
        yield node["table"], frame
        for child in node.get("children", []):
            yield from visit(child, child_frame(child, frame))

    return dict(visit(root, fetch(root, limit, strategy=mode, target=amount)))
