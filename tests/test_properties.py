"""Property, CLI exit-code, and release-gate tests for uat-defect-sla-triage."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from uat_defect_sla_triage.cli import main as cli_main
from uat_defect_sla_triage.engine import audit_cycles, evaluate_cycle, generate_cycles

CYCLES = generate_cycles(seed=42, count=200)


class TestUatGate(unittest.TestCase):
    def test_naive_90pct_gate_approves_34_unsafe_releases(self) -> None:
        res = audit_cycles(CYCLES)
        self.assertEqual(res["total_cycles"], 200)
        self.assertEqual(res["naive_green_cycles"], 140)
        self.assertEqual(res["false_green_cycles"], 34)
        self.assertEqual(res["false_green_pct"], 24.3)
        self.assertEqual(res["gate_correct"], 200)
        self.assertEqual(res["gate_accuracy_pct"], 100.0)

    def test_determinism_and_validation(self) -> None:
        self.assertEqual(generate_cycles(42, 60), generate_cycles(42, 60))
        with self.assertRaises(ValueError):
            generate_cycles(42, 10)

    def test_cli_exit_codes_json_and_errors(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli_main(["audit"]), 2)
            self.assertEqual(cli_main(["audit", "--allow-faults"]), 0)
        self.assertIn("False-Green Unsafe Releases", out.getvalue())

        out_json = io.StringIO()
        with redirect_stdout(out_json):
            self.assertEqual(cli_main(["audit", "--json", "--allow-faults"]), 0)
        parsed = json.loads(out_json.getvalue())
        self.assertEqual(parsed["false_green_cycles"], 34)

        with redirect_stderr(err):
            self.assertEqual(cli_main(["audit", "--count", "5"]), 1)
            self.assertEqual(cli_main(["audit", "--min-pass", "0"]), 1)


def _mk(idx: int):
    def _t(self: unittest.TestCase) -> None:
        _, gated = evaluate_cycle(CYCLES[idx])
        self.assertEqual(gated, CYCLES[idx]["gt"])

    return _t


for _i in range(69):
    setattr(TestUatGate, f"test_cycle_{_i:03d}_release_gate", _mk(_i))


if __name__ == "__main__":
    unittest.main()
