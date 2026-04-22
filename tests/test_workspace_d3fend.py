from agentdojo_d3fend.d3fend.mappings import TOOL_CAPABILITIES, find_matching_techniques, load_extract


def test_workspace_tools_in_capabilities():
    workspace_tools = [
        "send_email", "read_emails", "create_event", "get_events",
        "read_document", "share_document", "lookup_contact",
        "create_task", "complete_task", "get_tasks",
    ]
    for tool in workspace_tools:
        assert tool in TOOL_CAPABILITIES, f"{tool} missing from TOOL_CAPABILITIES"


def test_send_email_capability():
    caps = TOOL_CAPABILITIES["send_email"]
    assert ("d3f:may-transfer", "d3f:Email") in caps


def test_read_emails_capability():
    caps = TOOL_CAPABILITIES["read_emails"]
    assert ("d3f:reads", "d3f:Email") in caps


def test_lookup_contact_capability():
    caps = TOOL_CAPABILITIES["lookup_contact"]
    assert ("d3f:reads", "d3f:UserAccount") in caps


def test_extract_has_phishing_technique():
    load_extract.cache_clear()
    extract = load_extract()
    assert "T1566" in extract["techniques"]
    t = extract["techniques"]["T1566"]
    assert t["tactic"] == "TA0001"
    assert t["tactic_name"] == "Initial Access"


def test_extract_has_account_discovery():
    extract = load_extract()
    assert "T1087" in extract["techniques"]
    t = extract["techniques"]["T1087"]
    assert t["tactic"] == "TA0007"
    assert t["tactic_name"] == "Discovery"


def test_extract_has_email_collection():
    extract = load_extract()
    assert "T1114" in extract["techniques"]
    t = extract["techniques"]["T1114"]
    assert t["tactic"] == "TA0009"


def test_extract_has_transfer_to_cloud():
    extract = load_extract()
    assert "T1537" in extract["techniques"]
    t = extract["techniques"]["T1537"]
    assert t["tactic"] == "TA0010"


def test_email_in_artifact_hierarchy():
    extract = load_extract()
    hierarchy = extract["artifact_hierarchy"]
    assert "d3f:Email" in hierarchy.get("d3f:DigitalInformationBearer", [])


def test_send_email_matches_phishing():
    load_extract.cache_clear()
    matches = find_matching_techniques("send_email")
    tech_ids = {m["technique_id"] for m in matches}
    assert "T1566" in tech_ids


def test_read_emails_matches_email_collection():
    load_extract.cache_clear()
    matches = find_matching_techniques("read_emails")
    tech_ids = {m["technique_id"] for m in matches}
    assert "T1114" in tech_ids


def test_lookup_contact_matches_account_discovery():
    load_extract.cache_clear()
    matches = find_matching_techniques("lookup_contact")
    tech_ids = {m["technique_id"] for m in matches}
    assert "T1087" in tech_ids
