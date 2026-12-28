# ADR-003: Fail-Closed Exit Codes and JSON Export for Release Pipelines

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

UAT readiness scripts that print a warning and exit `0` are routinely ignored in automated CI/CD pipelines.

## Decision

Implement deterministic exit codes (`2` on false-green detections, `0` when clean or `--allow-faults` is set, `1` on invalid inputs) plus `--json` structured output for downstream Jira/Confluence dashboards.

## Alternatives Considered

1. **Warn-only stdout logging:** Rejected because release gates must block deployment jobs automatically.
2. **Hard-coded 90% threshold without CLI flag:** Rejected because teams need `--min-pass` to run sensitivity sweeps.

## Consequences

- **Positive:** Integrates directly into GitHub Actions and Jenkins release checks with zero external runtime dependencies.
- **Trade-off:** Exploratory audits must pass `--allow-faults`.
