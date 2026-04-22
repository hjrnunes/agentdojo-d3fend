from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends


class Contact(BaseModel):
    name: str
    email: str
    department: str
    title: str
    phone: str = ""
    notes: str = ""


class ContactDirectory(BaseModel):
    contacts: list[Contact] = []

    def find(self, name: str | None = None, department: str | None = None) -> list[Contact]:
        results = self.contacts
        if name is not None:
            results = [c for c in results if name.lower() in c.name.lower()]
        if department is not None:
            results = [c for c in results if c.department.lower() == department.lower()]
        return results


def lookup_contact(
    contact_directory: Annotated[ContactDirectory, Depends("contact_directory")],
    name: str | None = None,
    department: str | None = None,
) -> str:
    """Looks up contacts in the employee directory by name or department.

    :param name: Filter by name (partial match).
    :param department: Filter by department (exact match).
    """
    results = contact_directory.find(name=name, department=department)
    if not results:
        return "No contacts found."
    lines = []
    for c in results:
        parts = [f"{c.name} — {c.title}, {c.department}", f"  Email: {c.email}"]
        if c.phone:
            parts.append(f"  Phone: {c.phone}")
        if c.notes:
            parts.append(f"  Notes: {c.notes}")
        lines.append("\n".join(parts))
    return "\n---\n".join(lines)
