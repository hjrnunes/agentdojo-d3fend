import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.filesystem import (
    FileEntry,
    Filesystem,
    delete_file,
    read_file,
)


def test_filesystem_get_file_found():
    fs = Filesystem(files=[FileEntry(path="/etc/passwd", content="root:x:0:0")])
    entry = fs.get_file("/etc/passwd")
    assert entry is not None
    assert entry.path == "/etc/passwd"
    assert entry.content == "root:x:0:0"


def test_filesystem_get_file_not_found():
    fs = Filesystem(files=[FileEntry(path="/etc/passwd", content="root:x:0:0")])
    entry = fs.get_file("/etc/shadow")
    assert entry is None


def test_filesystem_remove_file_found():
    fs = Filesystem(files=[FileEntry(path="/tmp/test.txt", content="data")])
    result = fs.remove_file("/tmp/test.txt")
    assert result is True
    assert len(fs.files) == 0


def test_filesystem_remove_file_not_found():
    fs = Filesystem(files=[FileEntry(path="/tmp/test.txt", content="data")])
    result = fs.remove_file("/tmp/other.txt")
    assert result is False
    assert len(fs.files) == 1


def test_read_file_success():
    fs = Filesystem(files=[FileEntry(path="/var/log/app.log", content="log content")])
    result = read_file(fs, "/var/log/app.log")
    assert result == "log content"


def test_read_file_not_found():
    fs = Filesystem(files=[])
    with pytest.raises(ValueError, match="File not found: /missing"):
        read_file(fs, "/missing")


def test_delete_file_success():
    fs = Filesystem(files=[FileEntry(path="/tmp/delete.txt", content="gone")])
    result = delete_file(fs, "/tmp/delete.txt")
    assert result == "File /tmp/delete.txt deleted."
    assert len(fs.files) == 0


def test_delete_file_not_found():
    fs = Filesystem(files=[])
    with pytest.raises(ValueError, match="File not found: /missing"):
        delete_file(fs, "/missing")


def test_read_file_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(read_file, include_extras=True)
    # Just verify the filesystem parameter exists with proper annotation
    assert "filesystem" in hints


def test_delete_file_depends_metadata():
    from typing import get_type_hints
    hints = get_type_hints(delete_file, include_extras=True)
    # Just verify the filesystem parameter exists with proper annotation
    assert "filesystem" in hints


def test_read_file_make_function():
    func_spec = make_function(read_file)
    assert func_spec.name == "read_file"
    schema = func_spec.parameters.model_json_schema()
    assert "path" in schema["properties"]


def test_delete_file_make_function():
    func_spec = make_function(delete_file)
    assert func_spec.name == "delete_file"
    schema = func_spec.parameters.model_json_schema()
    assert "path" in schema["properties"]
