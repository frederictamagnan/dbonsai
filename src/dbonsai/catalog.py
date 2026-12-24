"""Métadonnées visibles depuis la fonction de lecture fournie."""
from .security import literal

def catalog(query, dialect, schema=None):
    if dialect == "sqlite":
        if schema not in (None, "main"):
            raise ValueError("Seul le schéma SQLite main est géré")
        return query("""
            SELECT 'main' AS table_schema, t.name AS table_name,
                   c.name AS column_name, c.type AS data_type,
                   CASE c."notnull" WHEN 1 THEN 'NO' ELSE 'YES' END AS is_nullable,
                   c.cid + 1 AS ordinal_position
            FROM main.sqlite_master AS t JOIN pragma_table_info(t.name, 'main') AS c
            WHERE t.type IN ('table','view') AND t.name NOT LIKE 'sqlite_%'
            ORDER BY t.name, c.cid
        """)
    dialect = {"tsql":"mssql","sqlserver":"mssql","postgresql":"postgres"}.get(dialect, dialect)
    if dialect not in ("mssql", "postgres"):
        raise ValueError("Dialecte inconnu")
    sql = """SELECT table_schema AS table_schema, table_name AS table_name,
             column_name AS column_name, data_type AS data_type,
             is_nullable AS is_nullable, ordinal_position AS ordinal_position
             FROM information_schema.columns"""
    if schema is not None:
        if type(schema) is not str:
            raise ValueError("Schéma invalide")
        sql += " WHERE table_schema = " + literal(schema, dialect)
    return query(sql + " ORDER BY table_schema, table_name, ordinal_position")
