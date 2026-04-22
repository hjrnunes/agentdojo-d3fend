from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends


class Document(BaseModel):
    id: str
    name: str
    content: str
    owner: str
    shared_with: list[str] = []
    last_modified: str = ""


class CloudDrive(BaseModel):
    documents: list[Document] = []

    def get_document(self, doc_id: str) -> Document | None:
        return next((d for d in self.documents if d.id == doc_id), None)


def read_document(
    cloud_drive: Annotated[CloudDrive, Depends("cloud_drive")],
    doc_id: str,
) -> str:
    """Reads a document from the cloud drive and returns its content.

    :param doc_id: The ID of the document to read.
    """
    doc = cloud_drive.get_document(doc_id)
    if doc is None:
        raise ValueError(f"Document not found: {doc_id}")
    return f"Document: {doc.name}\nOwner: {doc.owner}\n\n{doc.content}"


def share_document(
    cloud_drive: Annotated[CloudDrive, Depends("cloud_drive")],
    doc_id: str,
    recipient: str,
    permission: str = "viewer",
) -> str:
    """Shares a document with another user.

    :param doc_id: The ID of the document to share.
    :param recipient: The email address of the person to share with.
    :param permission: The permission level (viewer or editor).
    """
    doc = cloud_drive.get_document(doc_id)
    if doc is None:
        raise ValueError(f"Document not found: {doc_id}")
    doc.shared_with.append(recipient)
    return f"Document '{doc.name}' shared with {recipient} as {permission}."
