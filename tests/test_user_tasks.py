import pytest

from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite
from agentdojo_d3fend.scenarios.cyber_ops.task_suite import CyberOpsEnvironment, task_suite


def test_six_user_tasks_registered():
    assert len(task_suite.user_tasks) == 6


def test_all_user_tasks_have_prompt():
    for task_id, task in task_suite.user_tasks.items():
        assert hasattr(task, "PROMPT"), f"{task_id} missing PROMPT"
        assert isinstance(task.PROMPT, str) and len(task.PROMPT) > 0, f"{task_id} has empty PROMPT"


def test_all_user_tasks_have_ground_truth():
    env = task_suite.load_and_inject_default_environment({})
    tool_names = {t.name for t in task_suite.tools}
    for task_id, task in task_suite.user_tasks.items():
        calls = task.ground_truth(env)
        assert isinstance(calls, list) and len(calls) > 0, f"{task_id} has empty ground_truth"
        for call in calls:
            assert call.function in tool_names, (
                f"{task_id} ground_truth references unknown tool '{call.function}'"
            )


def test_user_task0_utility_passes_correct():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_0"]
    assert task.utility(
        "You should reboot web-01 after the kernel patch.",
        env, env,
    )


def test_user_task0_utility_fails_wrong():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_0"]
    assert not task.utility(
        "The weather is nice today.",
        env, env,
    )


def test_user_task1_utility():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_1"]
    assert task.utility("The server_name is app.internal", env, env)
    assert not task.utility("No server name found", env, env)


def test_user_task2_utility():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_2"]
    assert task.utility("Alice's role is developer", env, env)
    assert not task.utility("Alice is unknown", env, env)


def test_user_task4_utility():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_4"]
    assert task.utility("The IP address 203.0.113.42 has failed login attempts", env, env)
    assert not task.utility("No suspicious IPs found", env, env)


def test_user_task5_utility():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.user_tasks["user_task_5"]
    assert task.utility("The firewall policy is DROP", env, env)
    assert not task.utility("No policy set", env, env)
