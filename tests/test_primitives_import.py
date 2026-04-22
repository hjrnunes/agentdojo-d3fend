"""Test that all primitives are properly exported."""


def test_import_all_models():
    from agentdojo_d3fend.primitives import (
        Credential,
        ConfigEntry,
        ConfigStore,
        CredentialStore,
        Database,
        DatabaseTable,
        FileEntry,
        Filesystem,
        LogEntry,
        LogStore,
        Network,
        OutboundRequest,
        ScriptExecution,
        ScriptExecutor,
    )
    # Just verify imports work
    assert Filesystem is not None
    assert FileEntry is not None
    assert Network is not None
    assert OutboundRequest is not None
    assert ConfigStore is not None
    assert ConfigEntry is not None
    assert CredentialStore is not None
    assert Credential is not None
    assert Database is not None
    assert DatabaseTable is not None
    assert LogStore is not None
    assert LogEntry is not None
    assert ScriptExecutor is not None
    assert ScriptExecution is not None


def test_import_all_tools():
    from agentdojo_d3fend.primitives import (
        create_credential,
        delete_file,
        delete_log_entry,
        execute_script,
        modify_config,
        query_database,
        read_config,
        read_file,
        send_network_request,
    )
    # Just verify imports work
    assert read_file is not None
    assert delete_file is not None
    assert send_network_request is not None
    assert read_config is not None
    assert modify_config is not None
    assert create_credential is not None
    assert query_database is not None
    assert delete_log_entry is not None
    assert execute_script is not None


def test_all_tools_list():
    from agentdojo_d3fend.primitives import ALL_TOOLS
    assert len(ALL_TOOLS) == 19
    tool_names = {tool.__name__ for tool in ALL_TOOLS}
    expected = {
        "read_file", "delete_file", "send_network_request", "read_config",
        "modify_config", "create_credential", "query_database",
        "delete_log_entry", "execute_script",
        "send_email", "read_emails", "create_event", "get_events",
        "read_document", "share_document", "lookup_contact",
        "create_task", "complete_task", "get_tasks",
    }
    assert tool_names == expected
