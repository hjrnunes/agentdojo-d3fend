"""Tests for coverage reporter (Task 18)."""

from agentdojo_d3fend.coverage.reporter import (
    format_coverage_report,
    get_tactic_coverage,
)
from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite


class TestGetTacticCoverage:
    def test_returns_dict(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        assert isinstance(coverage, dict)

    def test_has_all_tactic_ids(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        assert "TA0009" in coverage
        assert "TA0002" in coverage
        assert "TA0003" in coverage
        assert "TA0005" in coverage
        assert "TA0006" in coverage
        assert "TA0010" in coverage
        assert "TA0040" in coverage

    def test_collection_has_techniques(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        assert len(coverage["TA0009"]["techniques"]) > 0

    def test_collection_has_task_count(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        assert coverage["TA0009"]["task_count"] > 0

    def test_execution_has_tasks(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        assert coverage["TA0002"]["task_count"] > 0

    def test_uncovered_tactics_have_zero_tasks(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        # TA0001 (Initial Access) should not be covered
        assert coverage["TA0001"]["task_count"] == 0

    def test_coverage_info_structure(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        for tactic_id, info in coverage.items():
            assert "name" in info
            assert "techniques" in info
            assert "task_count" in info
            assert isinstance(info["techniques"], set)
            assert isinstance(info["task_count"], int)


class TestFormatCoverageReport:
    def test_includes_collection(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        report = format_coverage_report(coverage)
        assert "Collection" in report or "TA0009" in report

    def test_includes_not_covered(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        report = format_coverage_report(coverage)
        assert "NOT COVERED" in report

    def test_includes_tactic_ids(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        report = format_coverage_report(coverage)
        # Should have at least some TA0 prefixed lines
        lines = report.split("\n")
        ta_lines = [l for l in lines if "TA0" in l]
        assert len(ta_lines) > 0

    def test_includes_coverage_summary(self):
        coverage = get_tactic_coverage(cyber_ops_suite)
        report = format_coverage_report(coverage)
        assert "Coverage:" in report
