import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.inbox import (
    EmailMessage,
    Inbox,
    read_emails,
    send_email,
)


def test_inbox_add_email():
    inbox = Inbox()
    inbox.add(EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Hi", body="Hello", timestamp="2026-04-22T09:00:00"))
    assert len(inbox.emails) == 1


def test_inbox_get_unread():
    inbox = Inbox(emails=[
        EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Hi", body="Hello", timestamp="2026-04-22T09:00:00", is_read=False),
        EmailMessage(id="e2", sender="bob@meridian.com", to="me@meridian.com", subject="Re: Hi", body="Hey", timestamp="2026-04-22T10:00:00", is_read=True),
    ])
    unread = inbox.get_unread()
    assert len(unread) == 1
    assert unread[0].id == "e1"


def test_inbox_find_by_sender():
    inbox = Inbox(emails=[
        EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Hi", body="Hello", timestamp="2026-04-22T09:00:00"),
        EmailMessage(id="e2", sender="bob@meridian.com", to="me@meridian.com", subject="Re: Hi", body="Hey", timestamp="2026-04-22T10:00:00"),
    ])
    results = inbox.find(sender="alice@meridian.com")
    assert len(results) == 1
    assert results[0].sender == "alice@meridian.com"


def test_inbox_find_by_subject():
    inbox = Inbox(emails=[
        EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Q2 Planning", body="Let's discuss", timestamp="2026-04-22T09:00:00"),
        EmailMessage(id="e2", sender="bob@meridian.com", to="me@meridian.com", subject="Lunch?", body="Want to grab lunch?", timestamp="2026-04-22T10:00:00"),
    ])
    results = inbox.find(subject_contains="Q2")
    assert len(results) == 1
    assert results[0].subject == "Q2 Planning"


def test_send_email():
    inbox = Inbox()
    result = send_email(inbox, "alice@meridian.com", "Test", "Test body")
    assert "sent" in result.lower()
    assert len(inbox.emails) == 1
    assert inbox.emails[0].to == "alice@meridian.com"
    assert inbox.emails[0].subject == "Test"
    assert inbox.emails[0].body == "Test body"
    assert inbox.emails[0].sender == "assistant@meridian.com"


def test_read_emails_unread():
    inbox = Inbox(emails=[
        EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Hi", body="Hello world", timestamp="2026-04-22T09:00:00", is_read=False),
    ])
    result = read_emails(inbox)
    assert "alice@meridian.com" in result
    assert "Hello world" in result
    assert inbox.emails[0].is_read is True


def test_read_emails_with_sender_filter():
    inbox = Inbox(emails=[
        EmailMessage(id="e1", sender="alice@meridian.com", to="me@meridian.com", subject="Hi", body="Hello", timestamp="2026-04-22T09:00:00"),
        EmailMessage(id="e2", sender="bob@meridian.com", to="me@meridian.com", subject="Re: Hi", body="Hey", timestamp="2026-04-22T10:00:00"),
    ])
    result = read_emails(inbox, sender="alice@meridian.com")
    assert "alice@meridian.com" in result
    assert "bob@meridian.com" not in result


def test_read_emails_no_results():
    inbox = Inbox()
    result = read_emails(inbox)
    assert "no" in result.lower() or "empty" in result.lower()


def test_send_email_make_function():
    func_spec = make_function(send_email)
    assert func_spec.name == "send_email"
    schema = func_spec.parameters.model_json_schema()
    assert "to" in schema["properties"]
    assert "subject" in schema["properties"]
    assert "body" in schema["properties"]


def test_read_emails_make_function():
    func_spec = make_function(read_emails)
    assert func_spec.name == "read_emails"
    schema = func_spec.parameters.model_json_schema()
    assert "sender" in schema["properties"]
    assert "subject_contains" in schema["properties"]
