"""The tables must also work on PostgreSQL (the demo database), not only on SQLite."""

from pid_scope.web.db import Base

# Column names PostgreSQL keeps for itself; a table that uses one cannot be created there.
POSTGRES_SYSTEM_COLUMNS = {"xmin", "xmax", "cmin", "cmax", "ctid", "tableoid", "oid"}


def test_no_column_uses_a_postgres_system_name():
    for table in Base.metadata.tables.values():
        clashes = {column.name for column in table.columns} & POSTGRES_SYSTEM_COLUMNS
        assert not clashes, f"table {table.name} uses reserved column names {clashes}"
