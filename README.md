# DBonsai

Sample rows from one table and follow their relationships into child tables.
Get one pandas DataFrame per table, even when no rows match.

Supports SQL Server, PostgreSQL and SQLite. Requires Python 3.9+.

## Quick start

From the project directory, run `python -m pip install .` and try
`python examples/sqlite_demo.py` with the bundled sample data.

For an existing SQLite database, run these snippets in order.

**Sample up to 100 customers**

```python
from dbonsai import open_sqlite

root = {"table": "customers", "sample_size": 100}
with open_sqlite("shop.db") as db:
    frames = db.sample({"root": root})

print(frames["customers"].head())
```

**Include their orders** (up to 500 total)

```python
root["children"] = [{
    "table": "orders",
    "parent_columns": ["id"],
    "child_columns": ["customer_id"],
    "limit": 500,
}]
with open_sqlite("shop.db") as db:
    frames = db.sample({"root": root})
```

**Count sampled orders per customer**

```python
print(frames["orders"].groupby("customer_id").size())
```

## SQL Server

Install Microsoft ODBC Driver 18 for SQL Server and run `python -m pip install pyodbc`.
Set `DBONSAI_ODBC` to a connection string for a read-only account, for example
`Driver={ODBC Driver 18 for SQL Server};Server=sql.example.com,1433;Database=shop;UID=reader;PWD=<password>;Encrypt=yes`.

```python
import os

import pyodbc
from dbonsai import from_dbapi

conn = pyodbc.connect(os.environ["DBONSAI_ODBC"])
try:
    db = from_dbapi(conn, dialect="mssql")
    print(db.tables("dbo"))
    frames = db.sample({
        "settings": {"sampling_strategy": "first"},
        "root": {"table": "dbo.customers", "sample_size": 100},
    })
finally:
    conn.close()

print(frames["dbo.customers"].head())
```

`first` returns up to 100 rows in no guaranteed order. Omit `settings` for SQL Server's
default `hybrid` sampling.

For PostgreSQL, use `from_dbapi(conn, dialect="postgres")`. If you already have a
function that takes SQL and returns a pandas DataFrame, use `Source(query, dialect)`.
Use trusted inputs.

## Local SQL

Install `python -m pip install ".[polars]"` and run `python examples/explore.py`
to join the sampled tables after closing the source connection.

See [Sampling options](SAMPLING.md) for strategies, limits and composite keys.
