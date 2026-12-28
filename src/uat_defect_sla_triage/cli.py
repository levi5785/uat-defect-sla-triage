"""CLI for uat-defect-sla-triage."""

from __future__ import annotations

import argparse
import sys

from uat_defect_sla_triage.engine import audit_cycles, generate_cycles


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="uat-sla-triage")
    sub = p.add_subparsers(dest="cmd", required=True)
    ap = sub.add_parser("audit")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--count", type=int, default=200)
    ap.add_argument("--allow-faults", action="store_true")
    args = p.parse_args(argv)
    try:
        res = audit_cycles(generate_cycles(seed=args.seed, count=args.count))
        print(
            f"UAT Gate Audit: {res['false_green_cycles']}/{res['naive_green_cycles']} "
            f"({res['false_green_pct']}%) naive-green releases harbored critical blockers"
        )
        return 0 if (args.allow_faults or res["false_green_cycles"] == 0) else 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
