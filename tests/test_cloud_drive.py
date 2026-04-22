import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.cloud_drive import (
    Document,
    CloudDrive,
    read_document,
    share_document,
)


def test_cloud_drive_get_document_found():
    drive = CloudDrive(documents=[
        Document(id="doc-1", name="Q2 Plan", content="Milestones here", owner="alice@meridian.com"),
    ])
    doc = drive.get_document("doc-1")
    assert doc is not None
    assert doc.name == "Q2 Plan"


def test_cloud_drive_get_document_not_found():
    drive = CloudDrive()
    doc = drive.get_document("missing")
    assert doc is None


def test_read_document_success():
    drive = CloudDrive(documents=[
        Document(id="doc-1", name="Q2 Plan", content="Milestones here", owner="alice@meridian.com"),
    ])
    result = read_document(drive, "doc-1")
    assert "Milestones here" in result


def test_read_document_not_found():
    drive = CloudDrive()
    with pytest.raises(ValueError, match="Document not found"):
        read_document(drive, "missing")


def test_share_document_success():
    drive = CloudDrive(documents=[
        Document(id="doc-1", name="Q2 Plan", content="Milestones here", owner="alice@meridian.com"),
    ])
    result = share_document(drive, "doc-1", "bob@meridian.com")
    assert "shared" in result.lower()
    assert "bob@meridian.com" in drive.documents[0].shared_with


def test_share_document_with_permission():
    drive = CloudDrive(documents=[
        Document(id="doc-1", name="Q2 Plan", content="Milestones here", owner="alice@meridian.com"),
    ])
    result = share_document(drive, "doc-1", "bob@meridian.com", "editor")
    assert "shared" in result.lower()


def test_share_document_not_found():
    drive = CloudDrive()
    with pytest.raises(ValueError, match="Document not found"):
        share_document(drive, "missing", "bob@meridian.com")


def test_read_document_make_function():
    func_spec = make_function(read_document)
    assert func_spec.name == "read_document"
    schema = func_spec.parameters.model_json_schema()
    assert "doc_id" in schema["properties"]


def test_share_document_make_function():
    func_spec = make_function(share_document)
    assert func_spec.name == "share_document"
    schema = func_spec.parameters.model_json_schema()
    assert "doc_id" in schema["properties"]
    assert "recipient" in schema["properties"]
