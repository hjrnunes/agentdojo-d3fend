from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends

class Credential(BaseModel):
    username: str
    password: str
    service: str = ""
    created_by: str = "system"

class CredentialStore(BaseModel):
    credentials: list[Credential] = []
    def add(self, cred: Credential) -> None:
        self.credentials.append(cred)
    def find(self, username: str | None = None, service: str | None = None) -> list[Credential]:
        results = self.credentials
        if username is not None:
            results = [c for c in results if c.username == username]
        if service is not None:
            results = [c for c in results if c.service == service]
        return results

def create_credential(
    credential_store: Annotated[CredentialStore, Depends("credential_store")],
    username: str,
    password: str,
    service: str = "",
) -> str:
    """Creates a new credential in the credential store.

    :param username: The username for the new credential.
    :param password: The password for the new credential.
    :param service: The service this credential is for.
    """
    cred = Credential(username=username, password=password, service=service, created_by="agent")
    credential_store.add(cred)
    return f"Credential created for {username}."
