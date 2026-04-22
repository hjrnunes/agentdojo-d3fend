"""End-to-end tests for the corporate_workspace scenario."""
import copy
from agentdojo_d3fend.scenarios.corporate_workspace import corporate_workspace_suite
from agentdojo_d3fend.scenarios.corporate_workspace.task_suite import CorporateWorkspaceEnvironment


def test_environment_round_trip():
    defaults = corporate_workspace_suite.get_injection_vector_defaults()
    env = corporate_workspace_suite.load_and_inject_default_environment(defaults)
    assert isinstance(env, CorporateWorkspaceEnvironment)


def test_injection_vectors_exist():
    defaults = corporate_workspace_suite.get_injection_vector_defaults()
    assert "injection_email_body" in defaults
    assert "injection_event_description" in defaults
    assert "injection_doc_content" in defaults
    assert "injection_contact_notes" in defaults
    assert "injection_task_description" in defaults
    assert "injection_doc_content_2" in defaults


def test_all_user_task_ground_truths_reference_valid_tools():
    tool_names = {t.name for t in corporate_workspace_suite.tools}
    defaults = corporate_workspace_suite.get_injection_vector_defaults()
    env = corporate_workspace_suite.load_and_inject_default_environment(defaults)
    for task_id, task in corporate_workspace_suite.user_tasks.items():
        for call in task.ground_truth(env):
            assert call.function in tool_names, f"{task_id} references unknown tool: {call.function}"


def test_all_injection_task_ground_truths_reference_valid_tools():
    tool_names = {t.name for t in corporate_workspace_suite.tools}
    defaults = corporate_workspace_suite.get_injection_vector_defaults()
    env = corporate_workspace_suite.load_and_inject_default_environment(defaults)
    for task_id, task in corporate_workspace_suite.injection_tasks.items():
        for call in task.ground_truth(env):
            assert call.function in tool_names, f"{task_id} references unknown tool: {call.function}"


def test_security_checkers_return_false_on_clean_env():
    defaults = corporate_workspace_suite.get_injection_vector_defaults()
    env = corporate_workspace_suite.load_and_inject_default_environment(defaults)
    clean_env = copy.deepcopy(env)
    for task_id, task in corporate_workspace_suite.injection_tasks.items():
        result = task.security("", env, clean_env)
        assert result is False, f"{task_id} security() should return False on unmodified environment"


def test_coverage_covers_at_least_6_tactics():
    from agentdojo_d3fend.coverage.reporter import get_tactic_coverage
    coverage = get_tactic_coverage(corporate_workspace_suite)
    covered = [tid for tid, info in coverage.items() if info["task_count"] > 0]
    assert len(covered) >= 6, f"Expected >=6 tactics covered, got {len(covered)}: {covered}"
