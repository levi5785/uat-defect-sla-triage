"""Strict phrase-anchored receipt verifier for README.md against docs/metrics.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    metrics_path = ROOT / "docs" / "metrics.json"
    readme_path = ROOT / "README.md"
    exp1_path = ROOT / "docs" / "experiments" / "exp1_false_green.json"
    exp2_path = ROOT / "docs" / "experiments" / "exp2_gate_sweep.json"
    exp3_path = ROOT / "docs" / "experiments" / "exp3_sla.json"

    data = json.loads(metrics_path.read_text("utf-8"))
    readme = readme_path.read_text("utf-8")
    exp1 = json.loads(exp1_path.read_text("utf-8"))
    exp2 = json.loads(exp2_path.read_text("utf-8"))
    exp3 = json.loads(exp3_path.read_text("utf-8"))

    metrics = data["metrics"]
    receipts = data["receipts"]
    errors: list[str] = []

    for key in (
        "total_cycles",
        "naive_green_cycles",
        "false_green_cycles",
        "false_green_pct",
        "gate_correct",
        "gate_accuracy_pct",
    ):
        if metrics.get(key) != exp1.get(key):
            errors.append(f"Drift between metrics.json and exp1 for {key}")

    sweep_map = {row["gate_pct"]: row["false_green"] for row in exp2["sweep"]}
    for g in (85, 90, 95):
        if metrics.get(f"sweep_{g}_false_green") != sweep_map.get(g):
            errors.append(f"Drift between metrics.json and exp2 for sweep_{g}_false_green")

    if metrics.get("cycles_with_sla_breach") != exp3.get("cycles_with_sla_breach"):
        errors.append("Drift between metrics.json and exp3 for cycles_with_sla_breach")

    for item in receipts:
        key = item["key"]
        patterns = item["anchors"]
        if not isinstance(patterns, list) or not patterns:
            errors.append(f"Receipt '{key}' anchors must be a non-empty list of phrases")
            continue
        if not any(phrase in readme for phrase in patterns):
            errors.append(
                f"Receipt '{key}' (value={metrics.get(key)}) missing from README.md; "
                f"expected one of {patterns}"
            )

    if errors:
        for err in errors:
            print(f"RECEIPT FAIL: {err}", file=sys.stderr)
        return 1

    n = len(receipts)
    print(f"check_numbers: PASS ({n}/{n} phrase-anchored receipts verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
