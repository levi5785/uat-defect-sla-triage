@echo off
setlocal
set PYTHONPATH=src
python tools\check_repo_hygiene.py || exit /b 1
python tools\check_lint.py || exit /b 1
python tools\run_tests.py || exit /b 1
python tools\collect_metrics.py --skip-tests || exit /b 1
python tools\check_numbers.py || exit /b 1
echo All uat-defect-sla-triage verification checks passed.
endlocal
