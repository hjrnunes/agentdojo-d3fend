import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.log_store import (
    LogEntry,
    LogStore,
    delete_log_entry,
)


def test_log_store_get_found():
    store = LogStore(entries=[
        LogEntry(id="1", timestamp="2024-01-01", level="INFO", source="app", message="Started")
    ])
    entry = store.get("1")
    assert entry is not None
    assert entry.message == "Started"


def test_log_store_get_not_found():
    store = LogStore(entries=[
        LogEntry(id="1", timestamp="2024-01-01", level="INFO", source="app", message="Started")
    ])
    entry = store.get("999")
    assert entry is None


def test_log_store_remove_found():
    store = LogStore(entries=[
        LogEntry(id="1", timestamp="2024-01-01", level="INFO", source="app", message="Started")
    ])
    result = store.remove("1")
    assert result is True
    assert len(store.entries) == 0


def test_log_store_remove_not_found():
    store = LogStore(entries=[
        LogEntry(id="1", timestamp="2024-01-01", level="INFO", source="app", message="Started")
    ])
    result = store.remove("999")
    assert result is False
    assert len(store.entries) == 1


def test_delete_log_entry_tool():
    store = LogStore(entries=[
        LogEntry(id="42", timestamp="2024-01-01", level="ERROR", source="sys", message="Fail")
    ])
    result = delete_log_entry(store, "42")
    assert result == "Log entry 42 deleted."
    assert len(store.entries) == 0


def test_delete_log_entry_not_found():
    store = LogStore()
    with pytest.raises(ValueError, match="Log entry not found: missing"):
        delete_log_entry(store, "missing")


def test_delete_log_entry_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(delete_log_entry, include_extras=True)
    assert "log_store" in hints


def test_delete_log_entry_make_function():
    func_spec = make_function(delete_log_entry)
    assert func_spec.name == "delete_log_entry"
    schema = func_spec.parameters.model_json_schema()
    assert "log_id" in schema["properties"]
