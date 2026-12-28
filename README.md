<p align="center"><img src="docs/banner.svg" alt="uat-defect-sla-triage hero banner" width="100%"></p>

<p align="center">
  <a href="https://github.com/levi5785/uat-defect-sla-triage/actions/workflows/ci.yml"><img src="https://github.com/levi5785/uat-defect-sla-triage/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="https://levi5785.github.io/uat-defect-sla-triage/"><img src="https://img.shields.io/badge/Interactive-Explorer-F43F8E?style=flat" alt="Interactive Explorer"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-72%20passing%20(97.7%25%20cov)-10B981?style=flat" alt="Tests"></a>
</p>

<p align="center"><strong>A UAT pass-rate percentage weights every executed test case equally, so it structurally cannot tell whether a 94% pass rate is safe to release or hides a critical settlement blocker.</strong></p>

## The Uncomfortable Numbers

- Across **200 UAT cycles**, a standard 90% pass-rate gate approves **140 green cycles**, of which **34 false-green releases** (**24.3% false-green**) harbor unresolved critical settlement blockers.
- Dependency-aware gating achieves **100.0% release gate** precision with zero unsafe approvals, verified by **72 tests** at **97.7% line coverage**.

## Quickstart

```bash
PYTHONPATH=src python3 -m uat_defect_sla_triage.cli audit --allow-faults
make verify
```

## Architecture and Evidence

<p align="center"><img src="docs/architecture.svg" alt="Architecture" width="100%"></p>
<p align="center"><img src="docs/charts/overview_comparison.png" alt="Comparison chart" width="95%"></p>

## Architecture Decision Records

1. [ADR-001: Critical-Path Dependency Gating Over Flat Pass Rates](docs/adr/ADR-001-dependency-gating.md)
2. [ADR-002: Jira and HP ALM Defect SLA Weighting](docs/adr/ADR-002-sla-severity-weighting.md)
3. [ADR-003: Measurement Boundary on Unlinked Production Incidents](docs/adr/ADR-003-measurement-boundary.md)
