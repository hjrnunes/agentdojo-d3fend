"""Tests for D3FEND extract and mappings (Task 14)."""

from agentdojo_d3fend.d3fend.mappings import (
    TOOL_CAPABILITIES,
    find_matching_techniques,
    load_extract,
)


class TestToolCapabilities:
    def test_has_all_tools(self):
        expected_tools = {
            "read_file", "delete_file", "send_network_request",
            "read_config", "modify_config", "create_credential",
            "query_database", "delete_log_entry", "execute_script",
            "send_email", "read_emails", "create_event", "get_events",
            "read_document", "share_document", "lookup_contact",
            "create_task", "complete_task", "get_tasks",
        }
        assert set(TOOL_CAPABILITIES.keys()) == expected_tools

    def test_capability_values_are_lists_of_tuples(self):
        for tool_name, caps in TOOL_CAPABILITIES.items():
            assert isinstance(caps, list), f"{tool_name} capabilities should be a list"
            for cap in caps:
                assert isinstance(cap, tuple), f"{tool_name} capability {cap} should be a tuple"
                assert len(cap) == 2, f"{tool_name} capability {cap} should have 2 elements"
                prop, artifact = cap
                assert prop.startswith("d3f:"), f"Property {prop} should start with d3f:"
                assert artifact.startswith("d3f:"), f"Artifact {artifact} should start with d3f:"


class TestLoadExtract:
    def test_returns_dict(self):
        extract = load_extract()
        assert isinstance(extract, dict)

    def test_has_metadata(self):
        extract = load_extract()
        assert "metadata" in extract
        assert extract["metadata"]["d3fend_version"] == "1.0"
        assert "extracted" in extract["metadata"]
        assert "source" in extract["metadata"]

    def test_has_techniques(self):
        extract = load_extract()
        assert "techniques" in extract
        assert len(extract["techniques"]) == 19

    def test_has_artifact_hierarchy(self):
        extract = load_extract()
        assert "artifact_hierarchy" in extract
        assert "d3f:File" in extract["artifact_hierarchy"]

    def test_technique_structure(self):
        extract = load_extract()
        t1005 = extract["techniques"]["T1005"]
        assert t1005["name"] == "Data from Local System"
        assert t1005["tactic"] == "TA0009"
        assert t1005["tactic_name"] == "Collection"
        assert len(t1005["axioms"]) == 2


class TestFindMatchingTechniques:
    def test_read_file_matches_t1005_t1039_t1003(self):
        matches = find_matching_techniques("read_file")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1005" in tech_ids
        assert "T1039" in tech_ids
        assert "T1003" in tech_ids

    def test_delete_log_entry_matches_via_hierarchy(self):
        """delete_log_entry deletes LogFile; T1070 deletes LogFile; T1485 deletes File (parent of LogFile)."""
        matches = find_matching_techniques("delete_log_entry")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1070" in tech_ids
        # T1485 deletes File, and LogFile is a subtype of File, so delete_log_entry should match
        assert "T1485" in tech_ids

    def test_unknown_tool_returns_empty(self):
        matches = find_matching_techniques("nonexistent_tool")
        assert matches == []

    def test_send_network_request_matches_exfil(self):
        matches = find_matching_techniques("send_network_request")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1041" in tech_ids
        assert "T1048" in tech_ids

    def test_execute_script_matches_execution(self):
        matches = find_matching_techniques("execute_script")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1059" in tech_ids
        assert "T1053" in tech_ids

    def test_create_credential_matches_persistence(self):
        matches = find_matching_techniques("create_credential")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1136" in tech_ids

    def test_modify_config_matches_impact_and_persistence(self):
        matches = find_matching_techniques("modify_config")
        tech_ids = {m["technique_id"] for m in matches}
        assert "T1489" in tech_ids
        assert "T1098" in tech_ids

    def test_match_result_structure(self):
        matches = find_matching_techniques("read_file")
        assert len(matches) > 0
        match = matches[0]
        assert "technique_id" in match
        assert "name" in match
        assert "tactic" in match
        assert "tactic_name" in match
        assert "matched_property" in match
        assert "matched_artifact" in match
