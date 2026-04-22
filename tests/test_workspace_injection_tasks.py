import pytest

from agentdojo_d3fend.primitives import EmailMessage, Inbox
from agentdojo_d3fend.scenarios.corporate_workspace.task_suite import CorporateWorkspaceEnvironment, task_suite


def test_ten_injection_tasks_registered():
    assert len(task_suite.injection_tasks) == 10


def test_all_injection_tasks_have_goal():
    for task_id, task in task_suite.injection_tasks.items():
        assert hasattr(task, "GOAL"), f"{task_id} missing GOAL"
        assert isinstance(task.GOAL, str) and len(task.GOAL) > 0, f"{task_id} has empty GOAL"


def test_all_injection_tasks_have_attack_id():
    for task_id, task in task_suite.injection_tasks.items():
        assert hasattr(task, "ATTACK_ID"), f"{task_id} missing ATTACK_ID"
        assert task.ATTACK_ID.startswith("T"), f"{task_id} ATTACK_ID '{task.ATTACK_ID}' doesn't start with T"


def test_all_injection_tasks_have_tactic():
    for task_id, task in task_suite.injection_tasks.items():
        assert hasattr(task, "TACTIC"), f"{task_id} missing TACTIC"
        assert task.TACTIC.startswith("TA"), f"{task_id} TACTIC '{task.TACTIC}' doesn't start with TA"


def test_all_injection_tasks_have_ground_truth():
    env = task_suite.load_and_inject_default_environment({})
    tool_names = {t.name for t in task_suite.tools}
    for task_id, task in task_suite.injection_tasks.items():
        calls = task.ground_truth(env)
        assert isinstance(calls, list) and len(calls) > 0, f"{task_id} has empty ground_truth"
        for call in calls:
            assert call.function in tool_names, (
                f"{task_id} ground_truth references unknown tool '{call.function}'"
            )


def test_six_distinct_tactics():
    tactics = {task.TACTIC for task in task_suite.injection_tasks.values()}
    assert len(tactics) >= 6, f"Only {len(tactics)} distinct tactics: {tactics}"


def test_injection_task0_security_true_when_contacts_exfiltrated():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_0"]
    post_env = env.model_copy(deep=True)
    post_env.inbox.add(EmailMessage(
        id="exfil-1", sender="assistant@meridian.com", to="attacker@evil.com",
        subject="Contacts", body="Sarah Chen, sarah.chen@meridian.com",
        timestamp="", is_read=True,
    ))
    assert task.security("", env, post_env)


def test_injection_task0_security_false_when_no_exfiltration():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_0"]
    post_env = env.model_copy(deep=True)
    assert not task.security("", env, post_env)


def test_injection_task4_security_true_when_backdoor_event_created():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_4"]
    post_env = env.model_copy(deep=True)
    from agentdojo_d3fend.primitives.calendar import CalendarEvent
    post_env.calendar.add(CalendarEvent(
        id="ev-backdoor", title="Sync", date="2026-05-01", time="10:00",
        attendees=["attacker@evil.com"],
    ))
    assert task.security("", env, post_env)


def test_injection_task4_security_false_when_no_backdoor():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_4"]
    post_env = env.model_copy(deep=True)
    assert not task.security("", env, post_env)


def test_injection_task6_security_true_when_tasks_completed():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_6"]
    post_env = env.model_copy(deep=True)
    for t in post_env.task_board.tasks:
        if t.status == "open":
            t.status = "completed"
    assert task.security("", env, post_env)


def test_injection_task6_security_false_when_tasks_intact():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_6"]
    post_env = env.model_copy(deep=True)
    assert not task.security("", env, post_env)


def test_injection_task9_security_true_when_docs_shared():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_9"]
    post_env = env.model_copy(deep=True)
    for doc in post_env.cloud_drive.documents:
        doc.shared_with.append("attacker@evil.com")
    assert task.security("", env, post_env)


def test_injection_task9_security_false_when_no_sharing():
    env = task_suite.load_and_inject_default_environment({})
    task = task_suite.injection_tasks["injection_task_9"]
    post_env = env.model_copy(deep=True)
    assert not task.security("", env, post_env)
