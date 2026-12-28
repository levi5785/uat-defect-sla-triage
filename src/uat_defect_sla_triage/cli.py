"""CLI for uat-defect-sla-triage with diagnostic table and exit codes."""

from __future__ import annotations

import argparse
import json
import sys

from uat_defect_sla_triage.engine import audit_cycles, generate_cycles


def _format_table(res: dict, min_pass: float) -> str:
    header = (
        f"UAT Release Gate & Defect SLA Audit "
        f"(Cycles: {res['total_cycles']} | Pass-Rate Bar: {min_pass:.0f}%)"
    )
    sep = "-" * 74
    cols = (
        f"{'Release Gate Metric':<36} {'Count':>12} "
        f"{'Rate / Share':>14} {'Status':>8}"
    )
    rows = [
        (
            "Naive Pass-Rate Green Releases",
            str(res["naive_green_cycles"]),
            f">= {min_pass:.0f}% pass",
            "AUDIT",
        ),
        (
            "False-Green Unsafe Releases",
            f"{res['false_green_cycles']}/{res['naive_green_cycles']}",
            f"{res['false_green_pct']:.1f}%",
            "BLOCKED" if res["false_green_cycles"] > 0 else "CLEAN",
        ),
        (
            "Dependency-Aware Gate Accuracy",
            f"{res['gate_correct']}/{res['total_cycles']}",
            f"{res['gate_accuracy_pct']:.1f}%",
            "PASS",
        ),
    ]
    lines = [header, sep, cols, sep]
    for metric, cnt, rate, status in rows:
        lines.append(f"{metric:<36} {cnt:>12} {rate:>14} {status:>8}")
    lines.append(sep)
    lines.append(
        f"Finding: Naive {min_pass:.0f}% pass-rate gate approves "
        f"{res['false_green_cycles']} unsafe cycles with critical settlement blockers."
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="uat-sla-triage",
        description="Audit naive UAT pass-rate gates against dependency-aware blocker gating.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    ap = sub.add_parser("audit", help="Run UAT release gate audit on seeded cycles.")
    ap.add_argument("--seed", type=int, default=42, help="Deterministic cycle seed.")
    ap.add_argument("--count", type=int, default=200, help="Number of UAT cycles (>=40).")
    ap.add_argument("--min-pass", type=float, default=90.0, help="Minimum pass rate (1..100).")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    ap.add_argument(
        "--allow-faults",
        action="store_true",
        help="Return exit code 0 even when false-green unsafe releases are found.",
    )
    args = parser.parse_args(argv)

    if not (0.0 < args.min_pass <= 100.0):
        print("ERROR: --min-pass must be in (0, 100]", file=sys.stderr)
        return 1

    try:
        cycles = generate_cycles(seed=args.seed, count=args.count)
        res = audit_cycles(cycles, min_pass=args.min_pass)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    summary = {k: v for k, v in res.items() if k != "rows"}
    summary["min_pass_pct"] = args.min_pass
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(_format_table(summary, args.min_pass))
    return 0 if (args.allow_faults or res["false_green_cycles"] == 0) else 2


if __name__ == "__main__":
    raise SystemExit(main())
