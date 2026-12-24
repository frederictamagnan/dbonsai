from collections import defaultdict, deque


def discover(schema, root, sample_size=100,
             max_depth=3, excluded_columns=None):

    excluded = set(excluded_columns or [])
    table_cols = defaultdict(set)
    col_tables = defaultdict(set)

    for row in schema.itertuples(index=False):

        table = f"{row.table_schema}.{row.table_name}"
        col = row.column_name

        table_cols[table]

        if col not in excluded:
            table_cols[table].add(col)
            col_tables[col].add(table)

    if root not in table_cols:
        raise ValueError(f"Unknown table: {root}")

    config = {
        "root": {
            "table": root,
            "sample_size": sample_size,
            "children": []
        }
    }

    visited = {root}
    queue = deque([(config["root"], 0)])

    while queue:

        node, depth = queue.popleft()

        if depth >= max_depth:
            continue

        for col in sorted(table_cols[node["table"]]):

            for target in sorted(col_tables[col]):

                if target in visited:
                    continue

                child = {
                    "table": target,
                    "parent_columns": [col],
                    "child_columns": [col],
                    "children": []
                }

                node["children"].append(child)
                visited.add(target)
                queue.append((child, depth + 1))

    return config