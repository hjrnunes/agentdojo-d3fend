"""Tests for generator CLI (Task 17)."""

from click.testing import CliRunner

from agentdojo_d3fend.generator.cli import main


class TestCLIHelp:
    def test_generate_help(self):
        runner = CliRunner()
        result = runner.invoke(main, ["generate", "--help"])
        assert result.exit_code == 0
        assert "Generate injection tasks" in result.output

    def test_coverage_help(self):
        runner = CliRunner()
        result = runner.invoke(main, ["coverage", "--help"])
        assert result.exit_code == 0
        assert "coverage" in result.output.lower()


class TestCLIGenerate:
    def test_generate_single_technique_stdout(self):
        runner = CliRunner()
        result = runner.invoke(main, ["generate", "--techniques", "T1005", "--stdout"])
        assert result.exit_code == 0
        assert "GenInjectionTask_T1005" in result.output

    def test_generate_auto_discover_stdout(self):
        runner = CliRunner()
        result = runner.invoke(main, ["generate", "--auto", "--stdout"])
        assert result.exit_code == 0
        assert "GenInjectionTask" in result.output

    def test_generate_multiple_techniques(self):
        runner = CliRunner()
        result = runner.invoke(main, ["generate", "--techniques", "T1005,T1059", "--stdout"])
        assert result.exit_code == 0
        assert "GenInjectionTask_T1005" in result.output
        assert "GenInjectionTask_T1059" in result.output


class TestCLICoverage:
    def test_coverage_exits_zero(self):
        runner = CliRunner()
        result = runner.invoke(main, ["coverage"])
        assert result.exit_code == 0

    def test_coverage_outputs_ta_lines(self):
        runner = CliRunner()
        result = runner.invoke(main, ["coverage"])
        assert result.exit_code == 0
        lines = result.output.split("\n")
        ta_lines = [l for l in lines if "TA0" in l]
        assert len(ta_lines) > 0
