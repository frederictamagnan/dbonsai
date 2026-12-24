"""SQL local sur l'extrait uniquement."""
import pandas as pd
from .security import checked, name

def as_polars(frames, overrides=None):
    import polars as pl
    hints = overrides or {}
    return {k: pl.from_pandas(v, schema_overrides=hints.get(k))
            if isinstance(v, pd.DataFrame) else v for k, v in frames.items()}

class LocalDB:
    def __init__(self, frames, config=None, aliases=None, overrides=None):
        self.aliases = {k: name((aliases or {}).get(k, k.replace(".", "__"))) for k in frames}
        if len(set(a.casefold() for a in self.aliases.values())) != len(frames):
            raise ValueError("Alias en conflit, préciser aliases")
        self.frames = as_polars(frames, overrides)
        self._root = config["root"] if config else None

    def tables(self):
        return list(self.aliases.values())

    def schema(self):
        return {self.aliases[k]: {c: str(t) for c, t in df.schema.items()}
                for k, df in self.frames.items()}

    def relationships(self):
        def walk(node):
            for child in node.get("children", []):
                yield {"parent": self.aliases[node["table"]],
                       "child": self.aliases[child["table"]],
                       "columns": list(zip(child["parent_columns"], child["child_columns"]))}
                yield from walk(child)
        return list(walk(self._root)) if self._root else []

    def query(self, sql):
        import polars as pl
        ctx = pl.SQLContext(eager=True)
        for key, frame in self.frames.items():
            ctx.register(self.aliases[key], frame)
        return ctx.execute(checked(sql))
