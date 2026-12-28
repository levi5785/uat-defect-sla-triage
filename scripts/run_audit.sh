#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=src python3 -m uat_defect_sla_triage.cli audit --allow-faults
