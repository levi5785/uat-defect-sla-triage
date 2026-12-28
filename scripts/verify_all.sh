#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
export PYTHONPATH="${ROOT_DIR}/src"
python3 tools/check_repo_hygiene.py
python3 tools/check_lint.py
python3 tools/run_tests.py
python3 tools/collect_metrics.py --skip-tests
python3 tools/check_numbers.py
