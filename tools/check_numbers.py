"""Verify every anchored metric phrase in docs/metrics.json directly against README.md."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    payload = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    readme_norm = re.sub(r"\s+", " ", (ROOT / "README.md").read_text(encoding="utf-8"))
    failures: list[str] = []

    for doc_rel in payload.get("checked_documents", []):
        if not (ROOT / doc_rel).is_file():
            failures.append(f"Missing companion document: {doc_rel}")

    for key, val in payload["metrics"].items():
        patterns = payload["anchors"].get(key, [])
        if not patterns:
            failures.append(f"No anchors for metric {key}={val}")
            continue
        cands = [p.format(val) for p in patterns]
        if not any(c in readme_norm for c in cands):
            failures.append(f"Metric {key}={val} missing from README.md (tried {cands})")

    if failures:
        for msg in failures:
            print(f"RECEIPTS FAIL: {msg}", file=sys.stderr)
        return 1
    print(f"Receipts OK: {len(payload['metrics'])}/{len(payload['metrics'])} metrics verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
