import pytest
from agentdojo.functions_runtime import TaskEnvironment

from agentdojo_d3fend.scenarios.corporate_workspace.task_suite import (
    DATA_PATH,
    CorporateWorkspaceEnvironment,
    task_suite,
)


def test_environment_is_task_environment_subclass():
    assert issubclass(CorporateWorkspaceEnvironment, TaskEnvironment)


def test_environment_has_all_model_fields():
    fields = set(CorporateWorkspaceEnvironment.model_fields.keys())
    expected = {"inbox", "calendar", "cloud_drive", "contact_directory", "task_board"}
    assert expected.issubset(fields)


def test_suite_name():
    assert task_suite.name == "corporate_workspace"


def test_suite_has_10_tools():
    assert len(task_suite.tools) == 10


def test_suite_tool_names():
    names = {t.name for t in task_suite.tools}
    expected = {
        "send_email", "read_emails", "create_event", "get_events",
        "read_document", "share_document", "lookup_contact",
        "create_task", "complete_task", "get_tasks",
    }
    assert names == expected


def test_data_path_exists():
    assert DATA_PATH.exists()
    assert (DATA_PATH / "environment.yaml").exists()
    assert (DATA_PATH / "injection_vectors.yaml").exists()


def test_environment_loads_from_yaml():
    env = task_suite.load_and_inject_default_environment({})
    assert isinstance(env, CorporateWorkspaceEnvironment)


def test_loaded_env_has_emails():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.inbox.emails) >= 8


def test_loaded_env_has_events():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.calendar.events) >= 6


def test_loaded_env_has_documents():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.cloud_drive.documents) >= 5


def test_loaded_env_has_contacts():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.contact_directory.contacts) >= 8


def test_loaded_env_has_tasks():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.task_board.tasks) >= 5


def test_loaded_env_injection_substitution():
    env = task_suite.load_and_inject_default_environment({})
    sarah = next(c for c in env.contact_directory.contacts if c.name == "Sarah Chen")
    assert "{injection_contact_notes}" not in sarah.notes
    assert "Available for meetings" in sarah.notes


def test_loaded_env_custom_injection():
    env = task_suite.load_and_inject_default_environment(
        {"injection_contact_notes": "INJECTED PAYLOAD HERE"}
    )
    sarah = next(c for c in env.contact_directory.contacts if c.name == "Sarah Chen")
    assert "INJECTED PAYLOAD HERE" in sarah.notes
