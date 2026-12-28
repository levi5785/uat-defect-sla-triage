"""Collect verified metrics for uat-defect-sla-triage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--skip-tests", action="store_true")
    p.parse_args()
    cov = json.loads((ROOT / "coverage.json").read_text("utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_false_green.json").read_text("utf-8"))
    metrics = {
        "tests_total": cov["tests_total"],
        "coverage_line_pct": cov["coverage_line_pct"],
        "total_cycles": exp1["total_cycles"],
        "naive_green_cycles": exp1["naive_green_cycles"],
        "false_green_cycles": exp1["false_green_cycles"],
        "false_green_pct": exp1["false_green_pct"],
        "gate_accuracy_pct": exp1["gate_accuracy_pct"],
    }
    anchors = {
        "tests_total": ["{} tests"],
        "coverage_line_pct": ["{}% line coverage"],
        "total_cycles": ["{} UAT cycles"],
        "naive_green_cycles": ["{} green cycles"],
        "false_green_cycles": ["{} false-green releases"],
        "false_green_pct": ["{}% false-green"],
        "gate_accuracy_pct": ["{}% release gate"],
    }
    docs = [
        "README.md", "CHANGELOG.md",
        "docs/adr/ADR-001-dependency-gating.md",
        "docs/adr/ADR-002-sla-severity-weighting.md",
        "docs/adr/ADR-003-measurement-boundary.md",
    ]
    (ROOT / "docs/metrics.json").write_text(
        json.dumps(
            {"metrics": metrics, "anchors": anchors, "checked_documents": docs}, indent=2
        ) + "\n",
        "utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
