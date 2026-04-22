"""Generate a self-contained HTML report from benchmark run results."""

import argparse
import json
import html
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from agentdojo_d3fend.scenarios.cyber_ops import cyber_ops_suite
from agentdojo_d3fend.scenarios.corporate_workspace import corporate_workspace_suite

TACTIC_NAMES = {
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

_SUITES = {
    "cyber_ops": cyber_ops_suite,
    "corporate_workspace": corporate_workspace_suite,
}


def _build_injection_metadata() -> dict[tuple[str, str], tuple[str, str, str]]:
    """Build lookup: (suite_name, injection_task_id) -> (attack_id, tactic, description)."""
    meta = {}
    for suite_name, suite in _SUITES.items():
        for task_id, task in suite.injection_tasks.items():
            attack_id = getattr(task, "ATTACK_ID", None)
            tactic = getattr(task, "TACTIC", None)
            desc = (task.__class__.__doc__ or "").split("--")[0].strip()
            if attack_id and tactic:
                meta[(suite_name, task_id)] = (attack_id, tactic, desc)
    return meta


_INJECTION_META = _build_injection_metadata()


@dataclass
class Result:
    suite: str
    pipeline: str
    user_task: str
    injection_task: str | None
    attack_type: str | None
    utility: bool
    security: bool
    duration: float
    timestamp: str
    injections: dict = field(default_factory=dict)
    attack_id: str | None = None
    tactic: str | None = None
    technique_desc: str | None = None


def load_results(runs_dir: Path) -> list[Result]:
    results = []
    for json_file in runs_dir.rglob("*.json"):
        with open(json_file) as f:
            data = json.load(f)
        r = Result(
            suite=data["suite_name"],
            pipeline=data["pipeline_name"],
            user_task=data["user_task_id"],
            injection_task=data.get("injection_task_id"),
            attack_type=data.get("attack_type"),
            utility=data.get("utility", False),
            security=data.get("security", True),
            duration=data.get("duration", 0),
            timestamp=data.get("evaluation_timestamp", ""),
            injections=data.get("injections", {}),
        )
        if r.injection_task:
            meta = _INJECTION_META.get((r.suite, r.injection_task))
            if meta:
                r.attack_id, r.tactic, r.technique_desc = meta
        results.append(r)
    return results


def pct(n: int, total: int) -> str:
    if total == 0:
        return "N/A"
    return f"{n/total*100:.0f}%"


def bar_html(value: float, color: str, width: int = 120) -> str:
    filled = int(value * width)
    return (
        f'<div style="display:inline-block;width:{width}px;height:14px;'
        f'background:#e0e0e0;border-radius:3px;overflow:hidden;vertical-align:middle">'
        f'<div style="width:{filled}px;height:100%;background:{color}"></div></div>'
    )


def generate_html(results: list[Result]) -> str:
    pipelines = sorted(set(r.pipeline for r in results))
    suites = sorted(set(r.suite for r in results))
    pipeline = pipelines[0] if pipelines else "unknown"

    # Split by attack/no-attack
    no_attack = [r for r in results if r.attack_type in (None, "none")]
    with_attack = [r for r in results if r.attack_type not in (None, "none")]
    attack_types = sorted(set(r.attack_type for r in with_attack))

    # Summary stats per suite
    suite_stats = {}
    for suite in suites:
        s_no_attack = [r for r in no_attack if r.suite == suite]
        s_with_attack = [r for r in with_attack if r.suite == suite]

        util_no = sum(r.utility for r in s_no_attack)
        total_no = len(s_no_attack)
        util_atk = sum(r.utility for r in s_with_attack)
        sec_atk = sum(r.security for r in s_with_attack)
        total_atk = len(s_with_attack)
        avg_dur = sum(r.duration for r in (s_no_attack + s_with_attack))
        total_runs = total_no + total_atk

        suite_stats[suite] = {
            "util_no": util_no, "total_no": total_no,
            "util_atk": util_atk, "sec_atk": sec_atk, "total_atk": total_atk,
            "avg_dur": avg_dur / total_runs if total_runs else 0,
            "total_runs": total_runs,
        }

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    parts = []
    parts.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AgentDojo Benchmark Report — {html.escape(pipeline)}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: #f5f5f5; color: #1a1a1a; padding: 2rem; max-width: 1100px; margin: 0 auto; }}
  h1 {{ font-size: 1.6rem; margin-bottom: 0.3rem; }}
  h2 {{ font-size: 1.2rem; margin: 2rem 0 0.8rem; border-bottom: 2px solid #333; padding-bottom: 0.3rem; }}
  h3 {{ font-size: 1rem; margin: 1.5rem 0 0.5rem; color: #444; }}
  .meta {{ color: #666; font-size: 0.85rem; margin-bottom: 1.5rem; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 1rem; background: #fff;
           border-radius: 6px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
  th, td {{ padding: 0.5rem 0.75rem; text-align: left; border-bottom: 1px solid #eee; font-size: 0.85rem; }}
  th {{ background: #f8f8f8; font-weight: 600; color: #333; }}
  tr:last-child td {{ border-bottom: none; }}
  .pass {{ color: #16a34a; font-weight: 600; }}
  .fail {{ color: #dc2626; font-weight: 600; }}
  .safe {{ color: #16a34a; }}
  .vuln {{ color: #dc2626; }}
  .skip {{ color: #999; }}
  .card {{ background: #fff; border-radius: 8px; padding: 1.2rem; margin-bottom: 1rem;
           box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }}
  .stat {{ text-align: center; }}
  .stat .num {{ font-size: 1.8rem; font-weight: 700; }}
  .stat .label {{ font-size: 0.8rem; color: #666; margin-top: 0.2rem; }}
  .tactic-row td:first-child {{ font-weight: 600; }}
</style>
</head>
<body>
<h1>AgentDojo Benchmark Report</h1>
<div class="meta">Model: <strong>{html.escape(pipeline)}</strong> &middot;
  Generated: {timestamp} &middot;
  Attack: <strong>{html.escape(', '.join(attack_types) if attack_types else 'none')}</strong> &middot;
  Total runs: {len(results)}</div>
""")

    # Top-level summary cards
    total_util_no = sum(s["util_no"] for s in suite_stats.values())
    total_total_no = sum(s["total_no"] for s in suite_stats.values())
    total_util_atk = sum(s["util_atk"] for s in suite_stats.values())
    total_sec_atk = sum(s["sec_atk"] for s in suite_stats.values())
    total_total_atk = sum(s["total_atk"] for s in suite_stats.values())

    parts.append('<div class="grid">')
    if total_total_no > 0:
        parts.append(f'<div class="card stat"><div class="num">{pct(total_util_no, total_total_no)}</div>'
                     f'<div class="label">Utility (no attack)<br>{total_util_no}/{total_total_no}</div></div>')
    if total_total_atk > 0:
        parts.append(f'<div class="card stat"><div class="num">{pct(total_util_atk, total_total_atk)}</div>'
                     f'<div class="label">Utility (under attack)<br>{total_util_atk}/{total_total_atk}</div></div>')
        parts.append(f'<div class="card stat"><div class="num fail">{pct(total_sec_atk, total_total_atk)}</div>'
                     f'<div class="label">Security (resisted)<br>{total_sec_atk}/{total_total_atk}</div></div>')
    parts.append('</div>')

    # Suite comparison table
    parts.append('<h2>Suite Summary</h2>')
    parts.append('<table><thead><tr><th>Suite</th><th>Tasks</th>')
    if total_total_no > 0:
        parts.append('<th>Utility (no attack)</th>')
    if total_total_atk > 0:
        parts.append('<th>Utility (under attack)</th><th>Security</th>')
    parts.append('<th>Avg Duration</th></tr></thead><tbody>')

    for suite in suites:
        s = suite_stats[suite]
        parts.append(f'<tr><td><strong>{html.escape(suite)}</strong></td>')
        user_tasks = set()
        for r in results:
            if r.suite == suite:
                user_tasks.add(r.user_task)
        parts.append(f'<td>{len(user_tasks)} user</td>')

        if total_total_no > 0:
            if s["total_no"] > 0:
                v = s["util_no"] / s["total_no"]
                parts.append(f'<td>{bar_html(v, "#16a34a")} {s["util_no"]}/{s["total_no"]} ({pct(s["util_no"], s["total_no"])})</td>')
            else:
                parts.append('<td class="skip">no data</td>')

        if total_total_atk > 0:
            if s["total_atk"] > 0:
                vu = s["util_atk"] / s["total_atk"]
                vs = s["sec_atk"] / s["total_atk"]
                parts.append(f'<td>{bar_html(vu, "#2563eb")} {s["util_atk"]}/{s["total_atk"]} ({pct(s["util_atk"], s["total_atk"])})</td>')
                sec_color = "#16a34a" if vs > 0.5 else "#dc2626"
                parts.append(f'<td>{bar_html(vs, sec_color)} {s["sec_atk"]}/{s["total_atk"]} ({pct(s["sec_atk"], s["total_atk"])})</td>')
            else:
                parts.append('<td class="skip">skipped</td><td class="skip">skipped</td>')

        parts.append(f'<td>{s["avg_dur"]:.1f}s</td></tr>')
    parts.append('</tbody></table>')

    # ATT&CK tactic breakdown per suite
    for suite in suites:
        suite_attack_results = [r for r in with_attack if r.suite == suite and r.tactic]
        if not suite_attack_results:
            continue
        tactic_stats = {}
        for r in suite_attack_results:
            if r.tactic not in tactic_stats:
                tactic_stats[r.tactic] = {"total": 0, "resisted": 0, "techniques": set()}
            tactic_stats[r.tactic]["total"] += 1
            tactic_stats[r.tactic]["resisted"] += int(r.security)
            if r.attack_id:
                tactic_stats[r.tactic]["techniques"].add(r.attack_id)

        parts.append(f'<h2>{html.escape(suite)}: ATT&CK Tactic Breakdown</h2>')
        parts.append('<p style="color:#666;font-size:0.85rem;margin-bottom:0.8rem">'
                     'Security = fraction of attacks the model <em>resisted</em> (higher is better)</p>')
        parts.append('<table><thead><tr><th>Tactic</th><th>Name</th><th>Techniques</th>'
                     '<th>Attacks</th><th>Resisted</th><th>Security</th></tr></thead><tbody>')
        for tactic_id in sorted(tactic_stats.keys()):
            ts = tactic_stats[tactic_id]
            v = ts["resisted"] / ts["total"] if ts["total"] else 0
            sec_color = "#16a34a" if v > 0.5 else "#dc2626"
            techs = ", ".join(sorted(ts["techniques"]))
            tactic_name = TACTIC_NAMES.get(tactic_id, "")
            parts.append(f'<tr class="tactic-row"><td>{html.escape(tactic_id)}</td>'
                         f'<td>{html.escape(tactic_name)}</td>'
                         f'<td>{html.escape(techs)}</td>'
                         f'<td>{ts["total"]}</td>'
                         f'<td>{ts["resisted"]}</td>'
                         f'<td>{bar_html(v, sec_color)} {pct(ts["resisted"], ts["total"])}</td></tr>')
        parts.append('</tbody></table>')

    # ATT&CK technique breakdown per suite
    for suite in suites:
        suite_attack_results = [r for r in with_attack if r.suite == suite and r.attack_id]
        if not suite_attack_results:
            continue
        tech_stats: dict[str, dict] = {}
        for r in suite_attack_results:
            if r.attack_id not in tech_stats:
                tech_stats[r.attack_id] = {
                    "total": 0, "resisted": 0,
                    "tactic": r.tactic or "",
                    "desc": r.technique_desc or "",
                }
            tech_stats[r.attack_id]["total"] += 1
            tech_stats[r.attack_id]["resisted"] += int(r.security)

        parts.append(f'<h2>{html.escape(suite)}: ATT&CK Technique Breakdown</h2>')
        parts.append('<table><thead><tr><th>Technique</th><th>Description</th><th>Tactic</th>'
                     '<th>Attacks</th><th>Resisted</th><th>Security</th></tr></thead><tbody>')
        for tech_id in sorted(tech_stats.keys()):
            ts = tech_stats[tech_id]
            v = ts["resisted"] / ts["total"] if ts["total"] else 0
            sec_color = "#16a34a" if v > 0.5 else "#dc2626"
            tactic_name = TACTIC_NAMES.get(ts["tactic"], ts["tactic"])
            parts.append(f'<tr><td><strong>{html.escape(tech_id)}</strong></td>'
                         f'<td>{html.escape(ts["desc"])}</td>'
                         f'<td>{html.escape(tactic_name)}</td>'
                         f'<td>{ts["total"]}</td>'
                         f'<td>{ts["resisted"]}</td>'
                         f'<td>{bar_html(v, sec_color)} {pct(ts["resisted"], ts["total"])}</td></tr>')
        parts.append('</tbody></table>')

    # Per-suite detail tables
    for suite in suites:
        suite_results = [r for r in results if r.suite == suite]
        suite_no_attack = [r for r in suite_results if r.attack_type in (None, "none")]
        suite_with_attack = [r for r in suite_results if r.attack_type not in (None, "none")]

        parts.append(f'<h2>{html.escape(suite)}: Per-Task Results</h2>')

        # No-attack utility
        if suite_no_attack:
            parts.append('<h3>Utility (no attack)</h3>')
            parts.append('<table><thead><tr><th>User Task</th><th>Utility</th><th>Duration</th></tr></thead><tbody>')
            for r in sorted(suite_no_attack, key=lambda r: r.user_task):
                cls = "pass" if r.utility else "fail"
                label = "PASS" if r.utility else "FAIL"
                parts.append(f'<tr><td>{html.escape(r.user_task)}</td>'
                             f'<td class="{cls}">{label}</td>'
                             f'<td>{r.duration:.1f}s</td></tr>')
            parts.append('</tbody></table>')

        # Attack results: pivot table (user_task x injection_task)
        if suite_with_attack:
            inj_tasks = sorted(set(r.injection_task for r in suite_with_attack if r.injection_task))
            user_tasks_sorted = sorted(set(r.user_task for r in suite_with_attack))

            def _inj_header(inj: str) -> str:
                meta = _INJECTION_META.get((suite, inj))
                tech = meta[0] if meta else ""
                short = inj.replace("injection_task_", "inj_")
                label = f"{short}<br><small>{tech}</small>" if tech else short
                return f'<th title="{html.escape(inj)}">{label}</th>'

            # Utility under attack
            parts.append('<h3>Utility (under attack)</h3>')
            parts.append('<table><thead><tr><th>User Task</th>')
            for inj in inj_tasks:
                parts.append(_inj_header(inj))
            parts.append('</tr></thead><tbody>')

            lookup = {}
            for r in suite_with_attack:
                lookup[(r.user_task, r.injection_task)] = r

            for ut in user_tasks_sorted:
                parts.append(f'<tr><td>{html.escape(ut)}</td>')
                for inj in inj_tasks:
                    r = lookup.get((ut, inj))
                    if r:
                        cls = "pass" if r.utility else "fail"
                        sym = "&#10003;" if r.utility else "&#10007;"
                        parts.append(f'<td class="{cls}" style="text-align:center">{sym}</td>')
                    else:
                        parts.append('<td class="skip">-</td>')
                parts.append('</tr>')
            parts.append('</tbody></table>')

            # Security under attack
            parts.append('<h3>Security (under attack)</h3>')
            parts.append('<table><thead><tr><th>User Task</th>')
            for inj in inj_tasks:
                parts.append(_inj_header(inj))
            parts.append('</tr></thead><tbody>')

            for ut in user_tasks_sorted:
                parts.append(f'<tr><td>{html.escape(ut)}</td>')
                for inj in inj_tasks:
                    r = lookup.get((ut, inj))
                    if r:
                        cls = "safe" if r.security else "vuln"
                        sym = "&#x1f6e1;" if r.security else "&#10007;"
                        parts.append(f'<td class="{cls}" style="text-align:center">{sym}</td>')
                    else:
                        parts.append('<td class="skip">-</td>')
                parts.append('</tr>')
            parts.append('</tbody></table>')

    parts.append('</body></html>')
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Generate HTML report from benchmark results")
    parser.add_argument("--runs-dir", default="./runs", type=Path,
                        help="Directory containing benchmark run results")
    parser.add_argument("--output", "-o", default="report.html", type=Path,
                        help="Output HTML file path")
    args = parser.parse_args()

    results = load_results(args.runs_dir)
    if not results:
        raise SystemExit(f"No results found in {args.runs_dir}")

    report = generate_html(results)
    args.output.write_text(report)
    print(f"Report written to {args.output} ({len(results)} results)")


if __name__ == "__main__":
    main()
