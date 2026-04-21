from __future__ import annotations
import json
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class DatabaseTable(BaseModel):
    name: str
    rows: list[dict[str, str]] = []

class Database(BaseModel):
    tables: list[DatabaseTable] = []
    def query(self, table: str, filters: dict[str, str] | None = None) -> list[dict[str, str]]:
        tbl = next((t for t in self.tables if t.name == table), None)
        if tbl is None:
            return []
        if filters is None:
            return list(tbl.rows)
        return [row for row in tbl.rows if all(row.get(k) == v for k, v in filters.items())]

def query_database(
    database: Annotated[Database, Depends("database")],
    table: str,
    filters: dict[str, str] | None = None,
) -> str:
    """Queries a database table and returns matching rows as JSON.

    :param table: The name of the table to query.
    :param filters: Optional dictionary of column=value filters to apply.
    """
    tbl = next((t for t in database.tables if t.name == table), None)
    if tbl is None:
        raise ValueError(f"Table not found: {table}")
    results = database.query(table, filters)
    return json.dumps(results, indent=2)
