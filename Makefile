PYTHON ?= python3
PYTHONPATH_VAL := src

.PHONY: audit hygiene lint test experiments receipts verify clean

audit:
	PYTHONPATH=$(PYTHONPATH_VAL) $(PYTHON) -m uat_defect_sla_triage.cli audit --allow-faults

hygiene:
	$(PYTHON) tools/check_repo_hygiene.py

lint:
	$(PYTHON) tools/check_lint.py

test:
	PYTHONPATH=$(PYTHONPATH_VAL) $(PYTHON) tools/run_tests.py

experiments:
	PYTHONPATH=$(PYTHONPATH_VAL) $(PYTHON) experiments/run_all.py

receipts:
	PYTHONPATH=$(PYTHONPATH_VAL) $(PYTHON) tools/collect_metrics.py --skip-tests
	$(PYTHON) tools/check_numbers.py

verify: hygiene lint test receipts

clean:
	rm -rf reports coverage.json junit.xml
