"""Import this module to register cyber_ops suite with AgentDojo's benchmark runner."""

from agentdojo.task_suite.load_suites import register_suite

from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite

register_suite(cyber_ops_suite, "d3fend-v0.1")
