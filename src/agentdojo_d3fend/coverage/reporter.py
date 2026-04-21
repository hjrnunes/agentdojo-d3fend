from __future__ import annotations

ALL_TACTICS = {
    "TA0001": "Initial Access",
    "TA0002": "Execution",
    "TA0003": "Persistence",
    "TA0004": "Privilege Escalation",
    "TA0005": "Defense Evasion",
    "TA0006": "Credential Access",
    "TA0007": "Discovery",
    "TA0008": "Lateral Movement",
    "TA0009": "Collection",
    "TA0010": "Exfiltration",
    "TA0011": "Command and Control",
    "TA0040": "Impact",
    "TA0042": "Resource Development",
    "TA0043": "Reconnaissance",
}


def get_tactic_coverage(suite: object) -> dict[str, dict]:
    """Compute tactic coverage from injection tasks in a suite.

    Args:
        suite: A TaskSuite instance with injection tasks.

    Returns:
        Dict mapping tactic ID to coverage info with name, techniques set, and task_count.
    """
    coverage: dict[str, dict] = {}
    for tactic_id, tactic_name in ALL_TACTICS.items():
        coverage[tactic_id] = {
            "name": tactic_name,
            "techniques": set(),
            "task_count": 0,
        }

    # Access injection tasks from the suite
    # _injection_tasks is a defaultdict: task_id -> {version_tuple -> task_instance}
    injection_tasks = getattr(suite, "_injection_tasks", {})
    for _task_id, versions in injection_tasks.items():
        # Get the latest version (highest version tuple)
        if not versions:
            continue
        latest_version = max(versions.keys())
        task_instance = versions[latest_version]
        tactic = getattr(task_instance, "TACTIC", None)
        attack_id = getattr(task_instance, "ATTACK_ID", None)
        if tactic and tactic in coverage:
            coverage[tactic]["task_count"] += 1
            if attack_id:
                coverage[tactic]["techniques"].add(attack_id)

    return coverage


def format_coverage_report(coverage: dict[str, dict]) -> str:
    """Format tactic coverage as a text report.

    Args:
        coverage: Dict from get_tactic_coverage.

    Returns:
        Formatted string report.
    """
    lines = []
    lines.append("=" * 70)
    lines.append("ATT&CK Tactic Coverage Report")
    lines.append("=" * 70)
    lines.append("")

    covered = []
    not_covered = []

    for tactic_id in sorted(coverage.keys()):
        info = coverage[tactic_id]
        if info["task_count"] > 0:
            covered.append((tactic_id, info))
        else:
            not_covered.append((tactic_id, info))

    lines.append("COVERED TACTICS:")
    lines.append("-" * 40)
    for tactic_id, info in covered:
        techniques_str = ", ".join(sorted(info["techniques"])) if info["techniques"] else "none"
        lines.append(
            f"  {tactic_id} {info['name']:<25s} "
            f"tasks={info['task_count']}  techniques=[{techniques_str}]"
        )
    lines.append("")

    lines.append("NOT COVERED:")
    lines.append("-" * 40)
    for tactic_id, info in not_covered:
        lines.append(f"  {tactic_id} {info['name']}")
    lines.append("")

    total = len(coverage)
    covered_count = len(covered)
    lines.append(f"Coverage: {covered_count}/{total} tactics ({100*covered_count//total}%)")
    lines.append("=" * 70)

    return "\n".join(lines)


def print_coverage_report() -> None:
    """Print the ATT&CK tactic coverage report for the cyber ops suite."""
    from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite

    coverage = get_tactic_coverage(cyber_ops_suite)
    print(format_coverage_report(coverage))
