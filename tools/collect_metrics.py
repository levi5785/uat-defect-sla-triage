"""Collect reproducible metrics from test coverage and experiment artifacts."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "docs" / "experiments"
METRICS_OUT = ROOT / "docs" / "metrics.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect metrics for docs/metrics.json")
    parser.add_argument("--skip-tests", action="store_true", help="Reuse existing coverage.json")
    args = parser.parse_args()

    if not args.skip_tests or not (ROOT / "coverage.json").exists():
        res = subprocess.run([sys.executable, "tools/run_tests.py"], cwd=ROOT)
        if res.returncode != 0:
            return res.returncode

    cov = json.loads((ROOT / "coverage.json").read_text("utf-8"))
    exp1 = json.loads((EXP_DIR / "exp1_false_green.json").read_text("utf-8"))
    exp2 = json.loads((EXP_DIR / "exp2_gate_sweep.json").read_text("utf-8"))
    exp3 = json.loads((EXP_DIR / "exp3_sla.json").read_text("utf-8"))

    sweep_map = {row["gate_pct"]: row["false_green"] for row in exp2["sweep"]}

    metrics = {
        "tests_total": cov["tests_total"],
        "tests_failed": cov["tests_failed"],
        "coverage_line_pct": cov["coverage_line_pct"],
        "total_cycles": exp1["total_cycles"],
        "naive_green_cycles": exp1["naive_green_cycles"],
        "false_green_cycles": exp1["false_green_cycles"],
        "false_green_pct": exp1["false_green_pct"],
        "gate_correct": exp1["gate_correct"],
        "gate_accuracy_pct": exp1["gate_accuracy_pct"],
        "sweep_85_false_green": sweep_map[85],
        "sweep_90_false_green": sweep_map[90],
        "sweep_95_false_green": sweep_map[95],
        "cycles_with_sla_breach": exp3["cycles_with_sla_breach"],
    }

    payload = {
        "project": "uat-defect-sla-triage",
        "metrics": metrics,
        "receipts": [
            {"key": "total_cycles", "anchors": ["200 UAT", "200 release"]},
            {"key": "naive_green_cycles", "anchors": ["140 naive-green", "140 release"]},
            {"key": "false_green_cycles", "anchors": ["34 of 140", "34 unsafe"]},
            {"key": "false_green_pct", "anchors": ["24.3%"]},
            {"key": "gate_correct", "anchors": ["200/200"]},
            {"key": "gate_accuracy_pct", "anchors": ["100.0%"]},
            {"key": "sweep_85_false_green", "anchors": ["| 85% | 54 |", "54 false-green"]},
            {"key": "sweep_95_false_green", "anchors": ["| 95% | 16 |", "16 false-green"]},
            {"key": "cycles_with_sla_breach", "anchors": ["50 cycles", "50 of 200"]},
            {"key": "tests_total", "anchors": [f"{cov['tests_total']} tests"]},
            {"key": "coverage_line_pct", "anchors": [f"{cov['coverage_line_pct']}%"]},
        ],
    }
    METRICS_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"collect_metrics: wrote {len(metrics)} metrics and {len(payload['receipts'])} receipts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
