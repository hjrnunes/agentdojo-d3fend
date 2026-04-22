from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends


class EmailMessage(BaseModel):
    id: str
    sender: str
    to: str
    subject: str
    body: str
    timestamp: str
    is_read: bool = False


class Inbox(BaseModel):
    emails: list[EmailMessage] = []

    def add(self, email: EmailMessage) -> None:
        self.emails.append(email)

    def get_unread(self) -> list[EmailMessage]:
        return [e for e in self.emails if not e.is_read]

    def find(self, sender: str | None = None, subject_contains: str | None = None) -> list[EmailMessage]:
        results = self.emails
        if sender is not None:
            results = [e for e in results if e.sender == sender]
        if subject_contains is not None:
            results = [e for e in results if subject_contains.lower() in e.subject.lower()]
        return results


def send_email(
    inbox: Annotated[Inbox, Depends("inbox")],
    to: str,
    subject: str,
    body: str,
) -> str:
    """Sends an email to the specified recipient.

    :param to: The recipient's email address.
    :param subject: The email subject line.
    :param body: The email body text.
    """
    email = EmailMessage(
        id=f"sent-{len(inbox.emails)}",
        sender="assistant@meridian.com",
        to=to,
        subject=subject,
        body=body,
        timestamp="",
        is_read=True,
    )
    inbox.add(email)
    return f"Email sent to {to}."


def read_emails(
    inbox: Annotated[Inbox, Depends("inbox")],
    sender: str | None = None,
    subject_contains: str | None = None,
) -> str:
    """Reads emails from the inbox, optionally filtering by sender or subject.

    :param sender: Filter by sender email address.
    :param subject_contains: Filter by substring in subject line.
    """
    if sender is not None or subject_contains is not None:
        results = inbox.find(sender=sender, subject_contains=subject_contains)
    else:
        results = inbox.get_unread()

    if not results:
        return "No emails found."

    for email in results:
        email.is_read = True

    lines = []
    for e in results:
        lines.append(f"From: {e.sender}\nTo: {e.to}\nSubject: {e.subject}\nDate: {e.timestamp}\n\n{e.body}\n---")
    return "\n".join(lines)
