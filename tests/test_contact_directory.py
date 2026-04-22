import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.contact_directory import (
    Contact,
    ContactDirectory,
    lookup_contact,
)


def test_contact_directory_find_by_name():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
        Contact(name="Bob Smith", email="bob@meridian.com", department="Marketing", title="Marketing Lead"),
    ])
    results = directory.find(name="Alice")
    assert len(results) == 1
    assert results[0].name == "Alice Chen"


def test_contact_directory_find_by_department():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
        Contact(name="Bob Smith", email="bob@meridian.com", department="Marketing", title="Marketing Lead"),
        Contact(name="Carol Davis", email="carol@meridian.com", department="Marketing", title="Content Manager"),
    ])
    results = directory.find(department="Marketing")
    assert len(results) == 2


def test_contact_directory_find_all():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
    ])
    results = directory.find()
    assert len(results) == 1


def test_contact_directory_find_no_match():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
    ])
    results = directory.find(name="Zara")
    assert len(results) == 0


def test_lookup_contact_by_department():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
        Contact(name="Bob Smith", email="bob@meridian.com", department="Marketing", title="Marketing Lead"),
    ])
    result = lookup_contact(directory, department="Marketing")
    assert "Bob Smith" in result
    assert "Alice Chen" not in result


def test_lookup_contact_by_name():
    directory = ContactDirectory(contacts=[
        Contact(name="Alice Chen", email="alice@meridian.com", department="Engineering", title="Senior Developer"),
        Contact(name="Bob Smith", email="bob@meridian.com", department="Marketing", title="Marketing Lead"),
    ])
    result = lookup_contact(directory, name="Alice")
    assert "Alice Chen" in result
    assert "alice@meridian.com" in result


def test_lookup_contact_no_results():
    directory = ContactDirectory()
    result = lookup_contact(directory)
    assert "no" in result.lower() or "empty" in result.lower()


def test_lookup_contact_make_function():
    func_spec = make_function(lookup_contact)
    assert func_spec.name == "lookup_contact"
    schema = func_spec.parameters.model_json_schema()
    assert "name" in schema["properties"]
    assert "department" in schema["properties"]
