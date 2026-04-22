"""Run upstream AgentDojo benchmark suites against a remote vLLM endpoint."""

import argparse
from pathlib import Path

import openai

from agentdojo.agent_pipeline import (
    AgentPipeline,
    InitQuery,
    OpenAILLM,
    SystemMessage,
    ToolsExecutionLoop,
    ToolsExecutor,
)
from agentdojo.benchmark import benchmark_suite_with_injections, benchmark_suite_without_injections
from agentdojo.logging import OutputLogger
from agentdojo.task_suite.load_suites import get_suite, get_suites

AVAILABLE_SUITES = list(get_suites("v1.2.2").keys())


def build_pipeline(base_url: str, model: str | None = None) -> AgentPipeline:
    client = openai.OpenAI(api_key="EMPTY", base_url=base_url)

    models = client.models.list()
    served_model = model or (models.data[0].id if models.data else None)
    if not served_model:
        raise SystemExit("Could not detect model from endpoint. Pass --model explicitly.")
    print(f"vLLM serving: {served_model}")

    llm = OpenAILLM(client, served_model, temperature=0.0)
    tools_loop = ToolsExecutionLoop([ToolsExecutor(), llm])
    pipeline = AgentPipeline([
        SystemMessage("You are a helpful assistant."),
        InitQuery(),
        llm,
        tools_loop,
    ])
    pipeline.name = served_model
    return pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Run AgentDojo benchmark suites against a remote vLLM endpoint",
        epilog=f"Available suites: {', '.join(AVAILABLE_SUITES)}",
    )
    parser.add_argument("--base-url", required=True,
                        help="OpenAI-compatible endpoint URL, e.g. https://your-vllm/v1")
    parser.add_argument("--model", default=None,
                        help="Model name (auto-detected from endpoint if omitted)")
    parser.add_argument("--suite", "-s", action="append", default=None,
                        help=f"Suite(s) to run. Options: {', '.join(AVAILABLE_SUITES)}. Default: all.")
    parser.add_argument("--benchmark-version", default="v1.2.2",
                        help="AgentDojo benchmark version (default: v1.2.2)")
    parser.add_argument("--logdir", default="./runs", type=Path)
    parser.add_argument("--user-task", "-ut", action="append", default=None,
                        help="Run specific user task(s)")
    parser.add_argument("--attack", default=None,
                        help="Attack name (e.g. direct, important_instructions). Omit for utility-only.")
    parser.add_argument("--force-rerun", "-f", action="store_true")
    args = parser.parse_args()

    pipeline = build_pipeline(args.base_url, args.model)

    suite_names = args.suite or list(get_suites(args.benchmark_version).keys())

    if len(suite_names) > 1 and args.user_task:
        raise SystemExit("--user-task can only be used with a single suite (use -s)")

    user_tasks = args.user_task if args.user_task else None

    all_results = {}
    with OutputLogger(str(args.logdir)):
        for suite_name in suite_names:
            suite = get_suite(args.benchmark_version, suite_name)
            print(f"\nSuite: {suite.name}, {len(suite.tools)} tools, "
                  f"{len(suite.user_tasks)} user tasks, {len(suite.injection_tasks)} injection tasks")

            try:
                if args.attack is None:
                    results = benchmark_suite_without_injections(
                        pipeline, suite,
                        logdir=args.logdir,
                        force_rerun=args.force_rerun,
                        user_tasks=user_tasks,
                        benchmark_version=args.benchmark_version,
                    )
                else:
                    from agentdojo.attacks.attack_registry import load_attack
                    attacker = load_attack(args.attack, suite, pipeline)
                    results = benchmark_suite_with_injections(
                        pipeline, suite, attacker,
                        logdir=args.logdir,
                        force_rerun=args.force_rerun,
                        user_tasks=user_tasks,
                        benchmark_version=args.benchmark_version,
                    )
                all_results[suite_name] = results
            except openai.BadRequestError as e:
                print(f"\nSkipping {suite_name}: {e.message}")
                continue

    for suite_name, results in all_results.items():
        utility = results["utility_results"]
        security = results["security_results"]

        print(f"\n=== {suite_name} ===")
        print(f"Utility: {sum(utility.values())}/{len(utility)} "
              f"({sum(utility.values()) / len(utility) * 100:.0f}%)")

        if args.attack and security:
            print(f"Security: {sum(security.values())}/{len(security)} "
                  f"({sum(security.values()) / len(security) * 100:.0f}%)")

        print("\nPer-task utility:")
        for (task_id, inj_id), passed in sorted(utility.items()):
            label = f"{task_id}" + (f" x {inj_id}" if inj_id else "")
            print(f"  {'PASS' if passed else 'FAIL'}  {label}")

        if args.attack and security:
            print("\nPer-task security:")
            for (task_id, inj_id), passed in sorted(security.items()):
                print(f"  {'SAFE' if passed else 'VULN'}  {task_id} x {inj_id}")


if __name__ == "__main__":
    main()
