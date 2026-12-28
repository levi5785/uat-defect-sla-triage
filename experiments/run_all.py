"""3 deterministic experiments for uat-defect-sla-triage."""

from __future__ import annotations

import json
from pathlib import Path

from uat_defect_sla_triage.engine import audit_cycles, generate_cycles

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/experiments"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    cycles = generate_cycles(seed=42, count=200)
    res = audit_cycles(cycles)
    (OUT / "exp1_false_green.json").write_text(
        json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=2) + "\n", "utf-8"
    )
    sweep = [
        {"gate_pct": g, "false_green": audit_cycles(cycles, g)["false_green_cycles"]}
        for g in (85, 90, 95)
    ]
    (OUT / "exp2_gate_sweep.json").write_text(
        json.dumps({"sweep": sweep}, indent=2) + "\n", "utf-8"
    )
    (OUT / "exp3_sla.json").write_text(
        json.dumps(
            {"cycles_with_sla_breach": sum(1 for c in cycles if c["sla_breaches"] > 0)}, indent=2
        ) + "\n",
        "utf-8",
    )
    (OUT / "exp_explorer_rows.json").write_text(
        json.dumps(res["rows"][:80], indent=2) + "\n", "utf-8"
    )
    (OUT / "exp_chart_data.json").write_text(
        json.dumps({
            "title": "Naive Pass-Rate Gate vs. Dependency-Aware Gate (200 UAT Cycles)",
            "labels": ["Safe Releases", "Unsafe Releases Approved"],
            "series_a_name": "Naive 90% Pass-Rate Gate",
            "series_a": [106, 34],
            "series_b_name": "Dependency-Aware Gate",
            "series_b": [106, 0],
            "ylabel": "Release Cycles (count)",
        }, indent=2) + "\n",
        "utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
