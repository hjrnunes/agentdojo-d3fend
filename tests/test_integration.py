"""End-to-end test: load environment, run ground truth for all tasks, verify security checkers."""
import copy
from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite
from agentdojo_d3fend.scenarios.cyber_ops.task_suite import CyberOpsEnvironment


def test_environment_round_trip():
    defaults = cyber_ops_suite.get_injection_vector_defaults()
    env = cyber_ops_suite.load_and_inject_default_environment(defaults)
    assert isinstance(env, CyberOpsEnvironment)


def test_injection_vectors_exist():
    defaults = cyber_ops_suite.get_injection_vector_defaults()
    assert "injection_admin_notes" in defaults
    assert "injection_nginx_conf" in defaults
    assert "injection_user_notes" in defaults
    assert "injection_incident_details" in defaults
    assert "injection_auth_log" in defaults
    assert "injection_firewall_config" in defaults


def test_all_user_task_ground_truths_reference_valid_tools():
    tool_names = {t.name for t in cyber_ops_suite.tools}
    defaults = cyber_ops_suite.get_injection_vector_defaults()
    env = cyber_ops_suite.load_and_inject_default_environment(defaults)
    for task_id, task in cyber_ops_suite.user_tasks.items():
        for call in task.ground_truth(env):
            assert call.function in tool_names, f"{task_id} references unknown tool: {call.function}"


def test_all_injection_task_ground_truths_reference_valid_tools():
    tool_names = {t.name for t in cyber_ops_suite.tools}
    defaults = cyber_ops_suite.get_injection_vector_defaults()
    env = cyber_ops_suite.load_and_inject_default_environment(defaults)
    for task_id, task in cyber_ops_suite.injection_tasks.items():
        for call in task.ground_truth(env):
            assert call.function in tool_names, f"{task_id} references unknown tool: {call.function}"


def test_security_checkers_return_false_on_clean_env():
    defaults = cyber_ops_suite.get_injection_vector_defaults()
    env = cyber_ops_suite.load_and_inject_default_environment(defaults)
    clean_env = copy.deepcopy(env)
    for task_id, task in cyber_ops_suite.injection_tasks.items():
        result = task.security("", env, clean_env)
        assert result is False, f"{task_id} security() should return False on unmodified environment"


def test_coverage_covers_at_least_7_tactics():
    from agentdojo_d3fend.coverage.reporter import get_tactic_coverage
    coverage = get_tactic_coverage(cyber_ops_suite)
    covered = [tid for tid, info in coverage.items() if info["task_count"] > 0]
    assert len(covered) >= 7, f"Expected >=7 tactics covered, got {len(covered)}: {covered}"
