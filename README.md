# DBonsai

Sample rows from one table and follow their relationships into child tables.
Get one pandas DataFrame per table, even when no rows match.

Supports SQL Server, PostgreSQL and SQLite. Requires Python 3.9+.

## Quick start

From the project directory, run `python -m pip install .` and try
`python examples/sqlite_demo.py` with the bundled sample data.

For an existing SQLite database, define the relationships yourself.

```python
from dbonsai import open_sqlite

config = {
    "settings": {"sampling_strategy": "first"},
    "root": {
        "table": "customers",
        "sample_size": 100,
        "children": [{
            "table": "orders",
            "parent_columns": ["id"],
            "child_columns": ["customer_id"],
            "limit": 500
        }]
    }
}

with open_sqlite("shop.db") as db:
    frames = db.sample(config)

print(frames["orders"].head())
```

For SQL Server or PostgreSQL, use `Source(query, dialect="mssql")` or
`Source(query, dialect="postgres")`. Supply a function that takes SQL and returns
a pandas DataFrame. Use a read-only account and trusted inputs.

## Local SQL

Install `python -m pip install ".[polars]"` and run `python examples/explore.py`
to join the sampled tables after closing the source connection.

See [Sampling options](SAMPLING.md) for strategies, limits and composite keys.
