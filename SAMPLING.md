# Sampling options

Only the root table is sampled. Descendants match the selected parent keys.

| Strategy | Behavior |
| --- | --- |
| first | Take up to N rows with no guaranteed order. |
| random | Randomly order eligible rows. Large tables can be expensive. Default for SQLite and PostgreSQL. |
| hybrid | Sample pages before filtering and shuffling. May return fewer than N rows or none. Default for SQL Server. |

SQL Server hybrid uses `oversampling_factor` (default 100). PostgreSQL hybrid requires
`sample_percent` in (0, 100]. SQLite does not support hybrid. No automatic retry.

- `max_rows_per_table` defaults to 2,000. A child's `limit` can lower it.
- `batch_size` defaults to 100 parent keys. Early batches can exhaust the row budget.
- Pair `parent_columns` and `child_columns` by position. Null keys are skipped.
- Use each table once. Match the exact column case returned by the driver.
- `columns` defaults to all columns. Join keys are added automatically.
- `filters` combines equality and null checks with AND.

There is no shared snapshot across queries. Check numeric key precision and database
collation. Limits may truncate relationships. The local schema reflects inferred
DataFrame types. Local SQL aliases replace dots with double underscores.

The SQL filter is a lexical check only. Never run untrusted SQL through this package.
