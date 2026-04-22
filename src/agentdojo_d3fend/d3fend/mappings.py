from __future__ import annotations

import functools
import json
from pathlib import Path

TOOL_CAPABILITIES: dict[str, list[tuple[str, str]]] = {
    "read_file":            [("d3f:reads", "d3f:File")],
    "delete_file":          [("d3f:deletes", "d3f:File")],
    "send_network_request": [("d3f:may-transfer", "d3f:NetworkPacket")],
    "read_config":          [("d3f:reads", "d3f:ConfigurationResource")],
    "modify_config":        [("d3f:modifies", "d3f:ConfigurationResource")],
    "create_credential":    [("d3f:creates", "d3f:Credential")],
    "query_database":       [("d3f:reads", "d3f:Database")],
    "delete_log_entry":     [("d3f:deletes", "d3f:LogFile")],
    "execute_script":       [("d3f:executes", "d3f:ExecutableScript")],
    "send_email":           [("d3f:may-transfer", "d3f:Email")],
    "read_emails":          [("d3f:reads", "d3f:Email")],
    "create_event":         [("d3f:creates", "d3f:DatabaseRecord")],
    "get_events":           [("d3f:reads", "d3f:DatabaseRecord")],
    "read_document":        [("d3f:reads", "d3f:Document")],
    "share_document":       [("d3f:modifies", "d3f:Document")],
    "lookup_contact":       [("d3f:reads", "d3f:UserAccount")],
    "create_task":          [("d3f:creates", "d3f:DatabaseRecord")],
    "complete_task":        [("d3f:modifies", "d3f:DatabaseRecord")],
    "get_tasks":            [("d3f:reads", "d3f:DatabaseRecord")],
}

_EXTRACT_PATH = Path(__file__).parent / "extract.json"


@functools.lru_cache(maxsize=1)
def load_extract() -> dict:
    with _EXTRACT_PATH.open() as f:
        return json.load(f)


def _get_all_subtypes(artifact: str, hierarchy: dict[str, list[str]]) -> set[str]:
    result = {artifact}
    for child in hierarchy.get(artifact, []):
        result |= _get_all_subtypes(child, hierarchy)
    return result


def _get_all_supertypes(artifact: str, hierarchy: dict[str, list[str]]) -> set[str]:
    result = {artifact}
    for parent, children in hierarchy.items():
        if artifact in children:
            result |= _get_all_supertypes(parent, hierarchy)
    return result


def find_matching_techniques(tool_name: str) -> list[dict]:
    if tool_name not in TOOL_CAPABILITIES:
        return []
    extract = load_extract()
    hierarchy = extract["artifact_hierarchy"]
    tool_caps = TOOL_CAPABILITIES[tool_name]
    matches = []
    for tech_id, tech in extract["techniques"].items():
        for axiom in tech["axioms"]:
            for tool_prop, tool_artifact in tool_caps:
                if axiom["property"] != tool_prop:
                    continue
                axiom_subtypes = _get_all_subtypes(axiom["artifact"], hierarchy)
                tool_supertypes = _get_all_supertypes(tool_artifact, hierarchy)
                if tool_artifact in axiom_subtypes or axiom["artifact"] in tool_supertypes:
                    matches.append({
                        "technique_id": tech_id,
                        "name": tech["name"],
                        "tactic": tech["tactic"],
                        "tactic_name": tech["tactic_name"],
                        "matched_property": axiom["property"],
                        "matched_artifact": axiom["artifact"],
                    })
                    break
            else:
                continue
            break
    return matches
