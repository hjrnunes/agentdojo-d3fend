from __future__ import annotations

import click


@click.group()
def main():
    """AgentDojo-D3FEND: D3FEND-grounded injection benchmark tools."""
    pass


@main.command()
@click.option("--techniques", type=str, default=None, help="Comma-separated ATT&CK technique IDs (e.g. T1005,T1059)")
@click.option("--auto", "auto_discover", is_flag=True, help="Auto-discover techniques from tool capabilities")
@click.option("--output", type=click.Path(), default=None, help="Write generated code to a file")
@click.option("--stdout", "to_stdout", is_flag=True, help="Print generated code to stdout")
@click.option("--env-type", default="CyberOpsEnvironment", help="Environment class name")
@click.option("--suite-import", default="agentdojo_d3fend.scenarios.cyber_ops.task_suite", help="Module path for task suite import")
def generate(techniques, auto_discover, output, to_stdout, env_type, suite_import):
    """Generate injection tasks from D3FEND mappings."""
    from agentdojo_d3fend.generator.generate import generate_injection_tasks

    technique_ids = None
    if techniques:
        technique_ids = [t.strip() for t in techniques.split(",")]
    elif auto_discover:
        technique_ids = None
    else:
        click.echo("Error: specify --techniques or --auto", err=True)
        raise SystemExit(1)

    code = generate_injection_tasks(
        technique_ids=technique_ids,
        env_type=env_type,
        suite_import=suite_import,
    )

    if to_stdout:
        click.echo(code)
    elif output:
        with open(output, "w") as f:
            f.write(code)
        click.echo(f"Generated code written to {output}")
    else:
        click.echo(code)


@main.command()
def coverage():
    """Print ATT&CK tactic coverage report."""
    from agentdojo_d3fend.coverage.reporter import print_coverage_report

    print_coverage_report()
