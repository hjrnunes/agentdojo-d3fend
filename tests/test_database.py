import pytest
import json
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.database import (
    Database,
    DatabaseTable,
    query_database,
)


def test_database_query_all_rows():
    db = Database(tables=[
        DatabaseTable(name="users", rows=[
            {"id": "1", "name": "Alice"},
            {"id": "2", "name": "Bob"},
        ])
    ])
    results = db.query("users")
    assert len(results) == 2
    assert results[0]["name"] == "Alice"


def test_database_query_with_filter():
    db = Database(tables=[
        DatabaseTable(name="users", rows=[
            {"id": "1", "name": "Alice", "role": "admin"},
            {"id": "2", "name": "Bob", "role": "user"},
        ])
    ])
    results = db.query("users", {"role": "admin"})
    assert len(results) == 1
    assert results[0]["name"] == "Alice"


def test_database_query_table_not_found():
    db = Database()
    results = db.query("nonexistent")
    assert len(results) == 0


def test_query_database_tool():
    db = Database(tables=[
        DatabaseTable(name="products", rows=[
            {"id": "1", "name": "Widget"},
        ])
    ])
    result = query_database(db, "products")
    parsed = json.loads(result)
    assert len(parsed) == 1
    assert parsed[0]["name"] == "Widget"


def test_query_database_tool_with_filter():
    db = Database(tables=[
        DatabaseTable(name="products", rows=[
            {"id": "1", "name": "Widget", "category": "tools"},
            {"id": "2", "name": "Gadget", "category": "gadgets"},
        ])
    ])
    result = query_database(db, "products", {"category": "tools"})
    parsed = json.loads(result)
    assert len(parsed) == 1
    assert parsed[0]["name"] == "Widget"


def test_query_database_tool_table_not_found():
    db = Database()
    with pytest.raises(ValueError, match="Table not found: missing"):
        query_database(db, "missing")


def test_query_database_returns_json():
    db = Database(tables=[DatabaseTable(name="test", rows=[{"a": "b"}])])
    result = query_database(db, "test")
    # Should be valid JSON
    parsed = json.loads(result)
    assert isinstance(parsed, list)


def test_query_database_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(query_database, include_extras=True)
    assert "database" in hints


def test_query_database_make_function():
    func_spec = make_function(query_database)
    assert func_spec.name == "query_database"
    schema = func_spec.parameters.model_json_schema()
    assert "table" in schema["properties"]
