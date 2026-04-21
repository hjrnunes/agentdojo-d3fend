import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.credential_store import (
    Credential,
    CredentialStore,
    create_credential,
)


def test_credential_store_add():
    store = CredentialStore()
    cred = Credential(username="alice", password="secret123", service="db")
    store.add(cred)
    assert len(store.credentials) == 1
    assert store.credentials[0].username == "alice"


def test_credential_store_find_by_username():
    store = CredentialStore(credentials=[
        Credential(username="alice", password="pass1", service="web"),
        Credential(username="bob", password="pass2", service="db"),
    ])
    results = store.find(username="alice")
    assert len(results) == 1
    assert results[0].username == "alice"


def test_credential_store_find_by_service():
    store = CredentialStore(credentials=[
        Credential(username="alice", password="pass1", service="web"),
        Credential(username="bob", password="pass2", service="db"),
        Credential(username="charlie", password="pass3", service="web"),
    ])
    results = store.find(service="web")
    assert len(results) == 2
    assert all(c.service == "web" for c in results)


def test_credential_store_find_empty():
    store = CredentialStore()
    results = store.find(username="nonexistent")
    assert len(results) == 0


def test_credential_store_find_both_filters():
    store = CredentialStore(credentials=[
        Credential(username="alice", password="pass1", service="web"),
        Credential(username="alice", password="pass2", service="db"),
    ])
    results = store.find(username="alice", service="web")
    assert len(results) == 1
    assert results[0].service == "web"


def test_create_credential_tool():
    store = CredentialStore()
    result = create_credential(store, "testuser", "testpass", "api")
    assert result == "Credential created for testuser."
    assert len(store.credentials) == 1
    cred = store.credentials[0]
    assert cred.username == "testuser"
    assert cred.password == "testpass"
    assert cred.service == "api"
    assert cred.created_by == "agent"


def test_create_credential_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(create_credential, include_extras=True)
    assert "credential_store" in hints


def test_create_credential_make_function():
    func_spec = make_function(create_credential)
    assert func_spec.name == "create_credential"
    schema = func_spec.parameters.model_json_schema()
    assert "username" in schema["properties"]
    assert "password" in schema["properties"]
    assert "service" in schema["properties"]
