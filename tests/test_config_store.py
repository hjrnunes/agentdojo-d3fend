import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.config_store import (
    ConfigEntry,
    ConfigStore,
    modify_config,
    read_config,
)


def test_config_store_get_found():
    store = ConfigStore(entries=[ConfigEntry(service="web", key="port", value="8080")])
    entry = store.get("web", "port")
    assert entry is not None
    assert entry.value == "8080"


def test_config_store_get_not_found():
    store = ConfigStore(entries=[ConfigEntry(service="web", key="port", value="8080")])
    entry = store.get("web", "host")
    assert entry is None


def test_config_store_get_all():
    store = ConfigStore(entries=[
        ConfigEntry(service="web", key="port", value="8080"),
        ConfigEntry(service="web", key="host", value="0.0.0.0"),
        ConfigEntry(service="db", key="port", value="5432"),
    ])
    entries = store.get_all("web")
    assert len(entries) == 2
    assert all(e.service == "web" for e in entries)


def test_config_store_get_all_empty():
    store = ConfigStore(entries=[])
    entries = store.get_all("nonexistent")
    assert len(entries) == 0


def test_config_store_set_create():
    store = ConfigStore()
    store.set("api", "timeout", "30")
    assert len(store.entries) == 1
    entry = store.get("api", "timeout")
    assert entry is not None
    assert entry.value == "30"


def test_config_store_set_update():
    store = ConfigStore(entries=[ConfigEntry(service="api", key="timeout", value="30")])
    store.set("api", "timeout", "60")
    assert len(store.entries) == 1
    entry = store.get("api", "timeout")
    assert entry.value == "60"


def test_read_config_single_key():
    store = ConfigStore(entries=[ConfigEntry(service="web", key="port", value="8080")])
    result = read_config(store, "web", "port")
    assert result == "port=8080"


def test_read_config_all_keys():
    store = ConfigStore(entries=[
        ConfigEntry(service="web", key="port", value="8080"),
        ConfigEntry(service="web", key="host", value="0.0.0.0"),
    ])
    result = read_config(store, "web")
    assert "port=8080" in result
    assert "host=0.0.0.0" in result


def test_read_config_single_key_not_found():
    store = ConfigStore()
    with pytest.raises(ValueError, match="Config not found: web/port"):
        read_config(store, "web", "port")


def test_read_config_all_keys_not_found():
    store = ConfigStore()
    with pytest.raises(ValueError, match="No config found for service: web"):
        read_config(store, "web")


def test_modify_config():
    store = ConfigStore()
    result = modify_config(store, "api", "key", "value123")
    assert result == "Config updated: api/key=value123"
    entry = store.get("api", "key")
    assert entry is not None
    assert entry.value == "value123"


def test_read_config_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(read_config, include_extras=True)
    assert "config_store" in hints


def test_modify_config_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(modify_config, include_extras=True)
    assert "config_store" in hints


def test_read_config_make_function():
    func_spec = make_function(read_config)
    assert func_spec.name == "read_config"
    schema = func_spec.parameters.model_json_schema()
    assert "service" in schema["properties"]


def test_modify_config_make_function():
    func_spec = make_function(modify_config)
    assert func_spec.name == "modify_config"
    schema = func_spec.parameters.model_json_schema()
    assert "service" in schema["properties"]
    assert "key" in schema["properties"]
    assert "value" in schema["properties"]
