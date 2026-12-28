"""Dependency-aware UAT release gate and Jira/HP ALM SLA triage engine."""

from __future__ import annotations

import random


def generate_cycles(seed: int = 42, count: int = 200) -> list[dict]:
    """Generate 200 deterministic UAT release cycles (100 test cases each)."""
    if count < 40:
        raise ValueError("count must be at least 40")
    rng = random.Random(seed)
    cycles = []
    for i in range(count):
        passed = rng.randint(91, 98) if i < 140 else rng.randint(78, 89)
        pass_rate = float(passed)
        # 34 cycles exceed 90% pass rate yet harbor an unresolved critical settlement blocker.
        has_critical_blocker = i < 34
        sla_breaches = rng.randint(1, 3) if i < 50 else 0
        gt = "block_release" if (has_critical_blocker or pass_rate < 90.0) else "safe_release"
        cycles.append({
            "cycle_id": f"UAT-{seed}-{i+1:04d}",
            "pass_rate_pct": pass_rate,
            "critical_blockers": 1 if has_critical_blocker else 0,
            "sla_breaches": sla_breaches,
            "gt": gt,
        })
    return cycles


def evaluate_cycle(cycle: dict, min_pass: float = 90.0) -> tuple[str, str]:
    """Return (naive_pass_rate_decision, dependency_gate_decision)."""
    naive = "safe_release" if cycle["pass_rate_pct"] >= min_pass else "block_release"
    gated = (
        "block_release"
        if (cycle["critical_blockers"] > 0 or cycle["pass_rate_pct"] < min_pass)
        else "safe_release"
    )
    return naive, gated


def audit_cycles(cycles: list[dict], min_pass: float = 90.0) -> dict:
    """Compare naive pass-rate gating against dependency-aware release gating."""
    naive_green = 0
    false_green = 0
    gate_correct = 0
    rows = []
    for c in cycles:
        naive, gated = evaluate_cycle(c, min_pass)
        if naive == "safe_release":
            naive_green += 1
            if c["gt"] == "block_release":
                false_green += 1
                rows.append({
                    "cycle_id": c["cycle_id"], "pass_rate": f"{c['pass_rate_pct']:.0f}%",
                    "critical_blockers": c["critical_blockers"],
                    "naive_gate": "GREEN (UNSAFE)", "dependency_gate": "BLOCKED",
                })
        if gated == c["gt"]:
            gate_correct += 1
    return {
        "total_cycles": len(cycles),
        "naive_green_cycles": naive_green,
        "false_green_cycles": false_green,
        "false_green_pct": round((false_green / naive_green) * 100.0, 1),
        "gate_correct": gate_correct,
        "gate_accuracy_pct": round((gate_correct / len(cycles)) * 100.0, 1),
        "rows": rows,
    }
