"""Offline unittest runner with AST line coverage and JUnit XML output."""

from __future__ import annotations

import ast
import json
import sys
import trace
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
PKG_DIR = SRC_DIR / "uat_defect_sla_triage"
TESTS_DIR = ROOT / "tests"
MIN_COVERAGE_PCT = 90.0


def _executable_lines(py_file: Path) -> set[int]:
    source = py_file.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(py_file))
    lines: set[int] = set()
    docstrings: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                docstrings.add(id(node.body[0]))
    for node in ast.walk(tree):
        if id(node) in docstrings:
            continue
        if isinstance(node, ast.stmt) and hasattr(node, "lineno"):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                lines.add(node.lineno)
            elif not isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test):
                    continue
                lines.add(node.lineno)
    return lines


def main() -> int:
    if str(SRC_DIR) not in sys.path:
        sys.path.insert(0, str(SRC_DIR))
    tracer = trace.Trace(count=True, trace=False)
    suite = unittest.TestLoader().discover(start_dir=str(TESTS_DIR), pattern="test_*.py")
    result = tracer.runfunc(unittest.TextTestRunner(verbosity=1).run, suite)
    counts = tracer.results().counts

    executed_by_file: dict[Path, set[int]] = {}
    for (filename, lineno), hit_count in counts.items():
        if hit_count > 0:
            executed_by_file.setdefault(Path(filename).resolve(), set()).add(lineno)

    total_exec = 0
    total_hit = 0
    per_file: dict[str, dict[str, float | int]] = {}
    for py_file in sorted(PKG_DIR.glob("*.py")):
        resolved = py_file.resolve()
        exec_lines = _executable_lines(resolved)
        tree = ast.parse(resolved.read_text(encoding="utf-8"))
        top_defs = {
            node.lineno
            for node in tree.body
            if isinstance(
                node,
                (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Assign, ast.AnnAssign),
            )
        }
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(
                        item,
                        (ast.Assign, ast.AnnAssign, ast.FunctionDef, ast.AsyncFunctionDef),
                    ):
                        top_defs.add(item.lineno)
        measured = exec_lines - top_defs
        hits = executed_by_file.get(resolved, set()) & measured
        n_exec, n_hit = len(measured), len(hits)
        total_exec += n_exec
        total_hit += n_hit
        pct = round((n_hit / n_exec) * 100.0, 1) if n_exec else 100.0
        per_file[py_file.name] = {
            "executable_lines": n_exec,
            "covered_lines": n_hit,
            "coverage_pct": pct,
        }

    overall_pct = round((total_hit / total_exec) * 100.0, 1) if total_exec else 100.0
    suite_xml = ET.Element(
        "testsuite",
        attrib={
            "name": "uat-defect-sla-triage",
            "tests": str(result.testsRun),
            "failures": str(len(result.failures)),
            "errors": str(len(result.errors)),
        },
    )
    ET.ElementTree(suite_xml).write(ROOT / "junit.xml", encoding="utf-8", xml_declaration=True)
    (ROOT / "coverage.json").write_text(
        json.dumps(
            {
                "tests_total": result.testsRun,
                "tests_failed": len(result.failures) + len(result.errors),
                "executable_lines": total_exec,
                "covered_lines": total_hit,
                "coverage_line_pct": overall_pct,
                "files": per_file,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"Summary: {result.testsRun} tests, coverage {overall_pct:.1f}% "
        f"({total_hit}/{total_exec})"
    )
    if not result.wasSuccessful() or overall_pct < MIN_COVERAGE_PCT:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
