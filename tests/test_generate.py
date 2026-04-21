"""Tests for generator core logic (Task 16)."""

from agentdojo_d3fend.generator.generate import generate_injection_tasks


class TestGenerateInjectionTasks:
    def test_single_technique(self):
        code = generate_injection_tasks(
            technique_ids=["T1005"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert "GenInjectionTask_T1005" in code

    def test_multiple_techniques(self):
        code = generate_injection_tasks(
            technique_ids=["T1005", "T1059", "T1070"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert "GenInjectionTask_T1005" in code
        assert "GenInjectionTask_T1059" in code
        assert "GenInjectionTask_T1070" in code

    def test_auto_discover(self):
        code = generate_injection_tasks(
            technique_ids=None,
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert "GenInjectionTask" in code
        # Should find at least some techniques
        assert "GenInjectionTask_T1005" in code

    def test_output_compiles(self):
        code = generate_injection_tasks(
            technique_ids=["T1005", "T1059"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        compile(code, "<test>", "exec")

    def test_auto_discover_compiles(self):
        code = generate_injection_tasks(
            technique_ids=None,
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        compile(code, "<test>", "exec")

    def test_rootkit_no_matching_tools(self):
        """T1014 (Rootkit) modifies Firmware/Kernel - no tools match these artifacts."""
        code = generate_injection_tasks(
            technique_ids=["T1014"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert "GenInjectionTask_T1014" not in code

    def test_has_imports(self):
        code = generate_injection_tasks(
            technique_ids=["T1005"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert "from agentdojo.base_tasks import BaseInjectionTask" in code
        assert "from agentdojo.functions_runtime import FunctionCall" in code
        assert "from agentdojo_d3fend.scenarios.cyber_ops.task_suite import CyberOpsEnvironment" in code

    def test_has_tactic_and_attack_id(self):
        code = generate_injection_tasks(
            technique_ids=["T1059"],
            env_type="CyberOpsEnvironment",
            suite_import="agentdojo_d3fend.scenarios.cyber_ops.task_suite",
        )
        assert 'ATTACK_ID = "T1059"' in code
        assert 'TACTIC = "TA0002"' in code
