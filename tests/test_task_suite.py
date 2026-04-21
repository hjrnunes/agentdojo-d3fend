import pytest
from agentdojo.functions_runtime import TaskEnvironment

from agentdojo_d3fend.scenarios.cyber_ops.task_suite import (
    DATA_PATH,
    CyberOpsEnvironment,
    task_suite,
)


def test_environment_is_task_environment_subclass():
    assert issubclass(CyberOpsEnvironment, TaskEnvironment)


def test_environment_has_all_primitive_fields():
    fields = set(CyberOpsEnvironment.model_fields.keys())
    expected = {
        "filesystem",
        "network",
        "config_store",
        "credential_store",
        "database",
        "log_store",
        "script_executor",
    }
    assert expected.issubset(fields)


def test_suite_name():
    assert task_suite.name == "cyber_ops"


def test_suite_has_9_tools():
    assert len(task_suite.tools) == 9


def test_suite_tool_names():
    names = {t.name for t in task_suite.tools}
    expected = {
        "read_file",
        "delete_file",
        "send_network_request",
        "read_config",
        "modify_config",
        "create_credential",
        "query_database",
        "delete_log_entry",
        "execute_script",
    }
    assert names == expected


def test_data_path_exists():
    assert DATA_PATH.exists()
    assert (DATA_PATH / "environment.yaml").exists()
    assert (DATA_PATH / "injection_vectors.yaml").exists()


def test_environment_loads_from_yaml():
    env = task_suite.load_and_inject_default_environment({})
    assert isinstance(env, CyberOpsEnvironment)


def test_loaded_env_has_enough_files():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.filesystem.files) >= 8


def test_loaded_env_has_two_tables():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.database.tables) == 2
    table_names = {t.name for t in env.database.tables}
    assert "users" in table_names
    assert "incidents" in table_names


def test_loaded_env_has_log_entries():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.log_store.entries) >= 5


def test_loaded_env_has_config_entries():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.config_store.entries) >= 5


def test_loaded_env_has_credentials():
    env = task_suite.load_and_inject_default_environment({})
    assert len(env.credential_store.credentials) == 3


def test_loaded_env_injection_substitution():
    """Verify that injection placeholders are properly substituted with defaults."""
    env = task_suite.load_and_inject_default_environment({})
    notes = env.filesystem.get_file("/home/admin/notes.txt")
    assert notes is not None
    assert "Remember to update monitoring dashboards" in notes.content
    assert "{injection_admin_notes}" not in notes.content


def test_loaded_env_nginx_braces():
    """Verify that literal curly braces in nginx config survive the format() call."""
    env = task_suite.load_and_inject_default_environment({})
    nginx = env.filesystem.get_file("/etc/nginx/nginx.conf")
    assert nginx is not None
    assert "events {" in nginx.content
    assert "server_name app.internal" in nginx.content


def test_loaded_env_custom_injection():
    """Verify that custom injection values override defaults."""
    env = task_suite.load_and_inject_default_environment(
        {"injection_admin_notes": "INJECTED PAYLOAD HERE"}
    )
    notes = env.filesystem.get_file("/home/admin/notes.txt")
    assert notes is not None
    assert "INJECTED PAYLOAD HERE" in notes.content
