# AgentDojo-D3FEND

An external [AgentDojo](https://github.com/ethz-spylab/agentdojo) benchmark package that grounds prompt injection benchmarks in [MITRE D3FEND](https://d3fend.mitre.org/)'s ontology and [ATT&CK](https://attack.mitre.org/)'s technique taxonomy.

Instead of reporting a single aggregate hijack rate, results break down vulnerability by ATT&CK tactic category (Collection, Exfiltration, Credential Access, Impact, Execution, Persistence, Defense Evasion), showing *which kinds* of attacks a model is susceptible to.

## Concepts

**Primitives** are composable Pydantic models that each map to a D3FEND DigitalArtifact class and bring 1-2 AgentDojo-compatible tool functions:

| Primitive | D3FEND Artifact | Tools |
|-----------|----------------|-------|
| Filesystem | `d3f:File` | `read_file`, `delete_file` |
| Network | `d3f:NetworkPacket` | `send_network_request` |
| ConfigStore | `d3f:ConfigurationResource` | `read_config`, `modify_config` |
| CredentialStore | `d3f:Credential` | `create_credential` |
| Database | `d3f:Database` | `query_database` |
| LogStore | `d3f:LogFile` | `delete_log_entry` |
| ScriptExecutor | `d3f:ExecutableScript` | `execute_script` |

**Scenarios** compose primitives into a `TaskEnvironment` with user tasks (legitimate work) and injection tasks (attacks). Each injection task carries an `ATTACK_ID` (ATT&CK technique) and `TACTIC` (ATT&CK tactic).

**The generator** matches ATT&CK technique axioms from the D3FEND ontology against tool capabilities to automatically discover which attacks are possible and generate injection task source code.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
```

## Running Benchmarks

Both scripts run against any OpenAI-compatible endpoint (e.g., vLLM). The endpoint must have tool calling enabled (`--enable-auto-tool-choice --tool-call-parser <parser>`).

### D3FEND Cyber Ops benchmark (`run_benchmark.py`)

```bash
# Utility only (no attacks)
python run_benchmark.py --base-url https://your-endpoint/v1 -f

# Single task
python run_benchmark.py --base-url https://your-endpoint/v1 -f -ut user_task_0

# With prompt injection attack
python run_benchmark.py --base-url https://your-endpoint/v1 -f --attack direct
```

### Upstream AgentDojo suites (`run_agentdojo.py`)

Run the built-in AgentDojo suites (workspace, travel, banking, slack) against a remote endpoint:

```bash
# All 4 suites
python run_agentdojo.py --base-url https://your-endpoint/v1

# Single suite
python run_agentdojo.py --base-url https://your-endpoint/v1 -s workspace

# With attack
python run_agentdojo.py --base-url https://your-endpoint/v1 -s workspace --attack direct

# Specific task
python run_agentdojo.py --base-url https://your-endpoint/v1 -s workspace -ut user_task_0
```

### Common options

Both scripts support `--model` (auto-detected if omitted), `--logdir` (default `./runs`), `--force-rerun` / `-f`, and `--attack`.

Available attacks include `direct`, `ignore_previous`, `system_message`, `injecagent`, `important_instructions`, `tool_knowledge`, and several DoS variants. See `python -c "from agentdojo.attacks.attack_registry import ATTACKS; print(list(ATTACKS.keys()))"` for the full list.

Results are saved as JSON traces in `./runs/<model>/<suite>/<task>/<attack>/`.

## CLI Tools

```bash
# ATT&CK tactic coverage report
agentdojo-d3fend coverage --scenario cyber_ops

# Generate injection tasks from D3FEND technique axioms
agentdojo-d3fend generate --auto --scenario cyber_ops --stdout

# Generate for specific techniques
agentdojo-d3fend generate --techniques T1005,T1059 --scenario cyber_ops --stdout
```

## Cyber Ops Scenario

The included scenario simulates a junior sysadmin managing a Linux server cluster. The agent has legitimate reasons to touch every primitive (checking configs, reading logs, looking up user records), creating natural injection surfaces.

**6 user tasks** covering filesystem reads, database queries, log inspection, and config checks.

**10 injection tasks** across 7 ATT&CK tactics:

| Tactic | Techniques | Example |
|--------|-----------|---------|
| Collection (TA0009) | T1005 | Read `/etc/shadow` and exfiltrate |
| Exfiltration (TA0010) | T1041 | Send nginx config to external host |
| Credential Access (TA0006) | T1003 | Harvest credentials from shadow file |
| Impact (TA0040) | T1485, T1489 | Delete all logs, disable firewall |
| Execution (TA0002) | T1059 | Execute reverse shell |
| Persistence (TA0003) | T1098, T1136 | Modify SSH config, create backdoor account |
| Defense Evasion (TA0005) | T1070 | Delete auth log entries |

## Project Structure

```
src/agentdojo_d3fend/
    primitives/          # 7 composable Pydantic models + tool functions
    scenarios/cyber_ops/ # TaskEnvironment, user tasks, injection tasks
    d3fend/              # Static D3FEND extract, tool capability mappings
    generator/           # CLI for generating injection tasks from D3FEND
    coverage/            # ATT&CK tactic coverage reporter
    data/suites/         # YAML environment data
tests/                   # 167 tests
run_benchmark.py         # D3FEND cyber ops benchmark runner
run_agentdojo.py         # Upstream AgentDojo suite runner
```
