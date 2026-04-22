# Changelog

## 0.2.0 (2026-04-22)

### Added

- Corporate workspace scenario: 5 models (Inbox, Calendar, CloudDrive, ContactDirectory, TaskBoard), 10 tools, 6 user tasks, 10 injection tasks across 6 ATT&CK tactics (Initial Access, Discovery, Collection, Exfiltration, Persistence, Impact).
- 4 new ATT&CK techniques in D3FEND extract: T1566 (Phishing), T1087 (Account Discovery), T1114 (Email Collection), T1537 (Transfer Data to Cloud Account). Extract now has 19 techniques.
- Multi-suite support in `run_benchmark.py` via `--suite` / `-s` flag.
- Generalized ATT&CK tactic breakdown in `generate_report.py` (works for any suite).
- Suite registration for corporate_workspace in `register.py`.
- 106 new tests (273 total).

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
