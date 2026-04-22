def test_import_workspace_models():
    from agentdojo_d3fend.primitives import (
        Calendar,
        CalendarEvent,
        CloudDrive,
        Contact,
        ContactDirectory,
        Document,
        EmailMessage,
        Inbox,
        TaskBoard,
        TaskItem,
    )
    assert Inbox is not None
    assert EmailMessage is not None
    assert Calendar is not None
    assert CalendarEvent is not None
    assert CloudDrive is not None
    assert Document is not None
    assert ContactDirectory is not None
    assert Contact is not None
    assert TaskBoard is not None
    assert TaskItem is not None


def test_import_workspace_tools():
    from agentdojo_d3fend.primitives import (
        complete_task,
        create_event,
        create_task,
        get_events,
        get_tasks,
        lookup_contact,
        read_document,
        read_emails,
        send_email,
        share_document,
    )
    assert send_email is not None
    assert read_emails is not None
    assert create_event is not None
    assert get_events is not None
    assert read_document is not None
    assert share_document is not None
    assert lookup_contact is not None
    assert create_task is not None
    assert complete_task is not None
    assert get_tasks is not None


def test_workspace_tools_in_all_tools():
    from agentdojo_d3fend.primitives import WORKSPACE_TOOLS
    assert len(WORKSPACE_TOOLS) == 10
    tool_names = {tool.__name__ for tool in WORKSPACE_TOOLS}
    assert tool_names == {
        "send_email",
        "read_emails",
        "create_event",
        "get_events",
        "read_document",
        "share_document",
        "lookup_contact",
        "create_task",
        "complete_task",
        "get_tasks",
    }


def test_all_tools_includes_workspace():
    from agentdojo_d3fend.primitives import ALL_TOOLS, WORKSPACE_TOOLS
    for tool in WORKSPACE_TOOLS:
        assert tool in ALL_TOOLS
