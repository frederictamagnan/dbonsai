"""Accès à une fonction existante, ou à un fichier SQLite en lecture seule."""
import sqlite3
from pathlib import Path
from contextlib import contextmanager
import pandas as pd
from .catalog import catalog
from .security import checked
from .sampler import sample

class Source:
    def __init__(self, query, dialect):
        self._read = query
        self.dialect = dialect

    def query(self, sql):
        return self._read(checked(sql))

    def schema(self, schema=None):
        return catalog(self._read, self.dialect, schema)

    def tables(self, schema=None):
        cols = self.schema(schema)
        return cols[["table_schema", "table_name"]].drop_duplicates(ignore_index=True)

    def sample(self, config):
        return sample(self._read, config, self.dialect)

@contextmanager
def open_sqlite(path):
    uri = Path(path).resolve(strict=True).as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        conn.execute("PRAGMA query_only=ON")
        yield Source(lambda sql: pd.read_sql_query(sql, conn), "sqlite")
    finally:
        conn.close()

def from_dbapi(connection, dialect):
    """Le client reste propriétaire de sa connexion DB-API 2.0."""
    def read(sql):
        cursor = connection.cursor()
        try:
            cursor.execute(sql)
            cols = [item[0] for item in cursor.description]
            return pd.DataFrame.from_records([tuple(r) for r in cursor.fetchall()], columns=cols)
        finally:
            cursor.close()
    return Source(read, dialect)
