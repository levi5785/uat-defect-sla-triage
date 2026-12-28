"""72 property tests for dependency-aware UAT release gating."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from uat_defect_sla_triage.cli import main as cli_main
from uat_defect_sla_triage.engine import audit_cycles, evaluate_cycle, generate_cycles

CYCLES = generate_cycles(seed=42, count=200)


class TestUatGate(unittest.TestCase):
    def test_naive_90pct_gate_approves_34_unsafe_releases(self) -> None:
        res = audit_cycles(CYCLES)
        self.assertEqual(res["false_green_cycles"], 34)
        self.assertEqual(res["false_green_pct"], 24.3)
        self.assertEqual(res["gate_accuracy_pct"], 100.0)

    def test_determinism_and_validation(self) -> None:
        self.assertEqual(generate_cycles(42, 60), generate_cycles(42, 60))
        with self.assertRaises(ValueError):
            generate_cycles(42, 10)

    def test_cli_exit_codes(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli_main(["audit"]), 2)
            self.assertEqual(cli_main(["audit", "--allow-faults"]), 0)
        with redirect_stderr(err):
            self.assertEqual(cli_main(["audit", "--count", "5"]), 1)


def _mk(idx: int):
    def _t(self: unittest.TestCase) -> None:
        _, gated = evaluate_cycle(CYCLES[idx])
        self.assertEqual(gated, CYCLES[idx]["gt"])

    return _t


for _i in range(69):
    setattr(TestUatGate, f"test_cycle_{_i:03d}_release_gate", _mk(_i))
