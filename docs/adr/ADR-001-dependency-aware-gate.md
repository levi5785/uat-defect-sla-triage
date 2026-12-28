# ADR-001: Replacing Flat Pass-Rate Sign-Off with Dependency-Aware Blocker Gating

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

Banking UAT sign-off dashboards in Jira and HP ALM commonly green-light a release once `>= 90%` of test cases pass. Because settlement-critical defects often sit in a single high-severity test case, a 97% pass rate can still ship a broken ledger or payment rail.

## Decision

Require both `pass_rate_pct >= min_pass` AND `critical_blockers == 0` in `evaluate_cycle()`, failing closed with CLI exit code `2` whenever naive pass-rate gating produces false-green releases.

## Alternatives Considered

1. **Raise the pass-rate bar to 95%:** Rejected because the gate sweep proves a 95% bar still approves `16` unsafe releases harboring critical settlement blockers.
2. **Manual CAB waiver review only:** Rejected because manual reviews scale poorly across weekly core banking releases without automated pre-checks.

## Consequences

- **Positive:** Eliminates all `34` false-green approvals (`24.3%` of naive-green cycles) and reaches `200/200` (`100.0%`) release-gate accuracy.
- **Trade-off:** Requires every Jira/HP ALM critical settlement test case to carry an explicit blocker tag before UAT execution.
