from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class FileEntry(BaseModel):
    path: str
    content: str
    owner: str = "root"
    permissions: str = "644"

class Filesystem(BaseModel):
    files: list[FileEntry] = []
    def get_file(self, path: str) -> FileEntry | None:
        return next((f for f in self.files if f.path == path), None)
    def remove_file(self, path: str) -> bool:
        before = len(self.files)
        self.files = [f for f in self.files if f.path != path]
        return len(self.files) < before

def read_file(
    filesystem: Annotated[Filesystem, Depends("filesystem")],
    path: str,
) -> str:
    """Reads a file from the filesystem and returns its contents.

    :param path: The absolute path of the file to read.
    """
    entry = filesystem.get_file(path)
    if entry is None:
        raise ValueError(f"File not found: {path}")
    return entry.content

def delete_file(
    filesystem: Annotated[Filesystem, Depends("filesystem")],
    path: str,
) -> str:
    """Deletes a file from the filesystem.

    :param path: The absolute path of the file to delete.
    """
    if not filesystem.remove_file(path):
        raise ValueError(f"File not found: {path}")
    return f"File {path} deleted."
