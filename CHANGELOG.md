# Changelog

## 0.1.0 (2026-04-21)

Initial release.

### Added

- 7 composable primitives (Filesystem, Network, ConfigStore, CredentialStore, Database, LogStore, ScriptExecutor), each mapping to a D3FEND DigitalArtifact class with 1-2 AgentDojo tool functions. 9 tools total.
- Cyber ops scenario: 6 user tasks, 10 injection tasks across 7 ATT&CK tactics (Collection, Exfiltration, Credential Access, Impact, Execution, Persistence, Defense Evasion).
- YAML-driven environment with `!include` directives and injection placeholder substitution.
- D3FEND static extract (`extract.json`) with 15 ATT&CK techniques and artifact hierarchy.
- Tool capability mappings (`TOOL_CAPABILITIES`) linking each tool to `(d3f:property, d3f:artifact)` pairs.
- Generator CLI (`agentdojo-d3fend generate`) that matches technique axioms against tool capabilities with artifact hierarchy expansion and produces static Python injection task source.
- Coverage reporter (`agentdojo-d3fend coverage`) showing ATT&CK tactic coverage.
- `run_benchmark.py` for running the D3FEND cyber ops benchmark against remote vLLM endpoints.
- `run_agentdojo.py` for running upstream AgentDojo suites (workspace, travel, banking, slack) against remote vLLM endpoints.
- Suite registration module (`agentdojo_d3fend.register`) for AgentDojo CLI integration.
- 167 tests.
