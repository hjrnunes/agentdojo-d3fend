# AgentDojo-D3FEND

## Project

External AgentDojo benchmark package that grounds prompt injection benchmarks in MITRE D3FEND's ontology and ATT&CK's technique taxonomy. Tool surfaces derive from D3FEND's DigitalArtifact hierarchy; injection tasks trace to ATT&CK technique IDs.

## Structure

- `src/agentdojo_d3fend/primitives/` — 7 composable Pydantic models (Filesystem, Network, ConfigStore, CredentialStore, Database, LogStore, ScriptExecutor), each with 1-2 AgentDojo tool functions using `Depends()`. 9 tools total.
- `src/agentdojo_d3fend/scenarios/cyber_ops/` — TaskEnvironment composing all 7 primitives, 6 user tasks, 10 injection tasks across 7 ATT&CK tactics.
- `src/agentdojo_d3fend/data/suites/cyber_ops/` — YAML environment data with `!include` directives and `{injection_*}` placeholders.
- `src/agentdojo_d3fend/d3fend/` — Static D3FEND extract (`extract.json`), tool capability mappings, OWL update script.
- `src/agentdojo_d3fend/generator/` — CLI that generates injection task Python source from D3FEND technique axioms.
- `src/agentdojo_d3fend/coverage/` — ATT&CK tactic coverage reporter.
- `tests/` — 167 tests.

## Commands

```bash
source venv/bin/activate
pytest tests/ -v                              # run tests
agentdojo-d3fend coverage --scenario cyber_ops # tactic coverage report
agentdojo-d3fend generate --auto --scenario cyber_ops --stdout  # generate injection tasks
python run_benchmark.py -f                    # run benchmark (requires vLLM endpoint)
python run_benchmark.py -f --attack direct    # run with prompt injection attack
```

## Conventions

- Tools must have docstrings with `:param` annotations (required by `make_function()`).
- Tool functions use `Annotated[Model, Depends("field_name")]` for environment binding.
- Injection tasks carry `ATTACK_ID` (ATT&CK technique) and `TACTIC` (ATT&CK tactic) class attributes.
- YAML files use `{{`/`}}` to escape literal braces that conflict with Python `.format()` substitution.

## Dependencies

- `agentdojo` — upstream benchmark framework (source at ../ethz-spylab/agentdojo)
- `pydantic`, `pyyaml`, `click` — runtime
- `rdflib` — dev only, for `update_extract.py`
