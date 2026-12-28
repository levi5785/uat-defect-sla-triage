"""Offline AST syntax, trailing-whitespace, and <= 100 char line-length linter."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_LEN = 100


def main() -> int:
    errors: list[str] = []
    checked = 0
    for rel_dir in ("src", "tests", "experiments", "tools"):
        base = ROOT / rel_dir
        if not base.is_dir():
            continue
        for py_file in sorted(base.rglob("*.py")):
            checked += 1
            rel = py_file.relative_to(ROOT).as_posix()
            text = py_file.read_text(encoding="utf-8")
            try:
                ast.parse(text, filename=rel)
            except SyntaxError as exc:
                errors.append(f"{rel}:{exc.lineno}: SyntaxError: {exc.msg}")
                continue
            for idx, line in enumerate(text.splitlines(), start=1):
                if line.endswith(" ") or line.endswith("\t"):
                    errors.append(f"{rel}:{idx}: trailing whitespace")
                if len(line) > MAX_LEN:
                    errors.append(f"{rel}:{idx}: length {len(line)} > {MAX_LEN}")
    if errors:
        for e in errors:
            print(f"LINT FAIL: {e}", file=sys.stderr)
        return 1
    print(f"Lint OK: {checked} Python files checked (max line length {MAX_LEN}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
