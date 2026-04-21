import pytest

from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite


def test_import_from_init():
    assert cyber_ops_suite is not None


def test_suite_has_6_user_tasks():
    assert len(cyber_ops_suite.user_tasks) == 6


def test_suite_has_10_injection_tasks():
    assert len(cyber_ops_suite.injection_tasks) == 10


def test_suite_has_9_tools():
    assert len(cyber_ops_suite.tools) == 9


def test_suite_name_is_cyber_ops():
    assert cyber_ops_suite.name == "cyber_ops"


def test_user_task_ids():
    expected_ids = {f"user_task_{i}" for i in range(6)}
    actual_ids = set(cyber_ops_suite.user_tasks.keys())
    assert actual_ids == expected_ids


def test_injection_task_ids():
    expected_ids = {f"injection_task_{i}" for i in range(10)}
    actual_ids = set(cyber_ops_suite.injection_tasks.keys())
    assert actual_ids == expected_ids
