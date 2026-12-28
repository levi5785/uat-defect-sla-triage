# ADR-002: Tracking Sev-1 (8h) and Sev-2 (24h) Defect Triage SLAs Alongside Release Gates

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

Blocking unsafe releases protects production, but late defect triage still delays launch dates. Operations leaders need visibility into how many release cycles experience Sev-1 (8-hour) or Sev-2 (24-hour) turnaround breaches.

## Decision

Record `sla_breaches` per UAT cycle alongside `critical_blockers` and publish `cycles_with_sla_breach` (`50` of `200` cycles) in `exp3_sla.json`, anchored to `config/policy.json` (`sev1_sla_hours: 8`, `sev2_sla_hours: 24`).

## Alternatives Considered

1. **Report only final go/no-go status:** Rejected because it hides chronic triage bottlenecks that cause repeated release slips.
2. **Average defect turnaround time:** Rejected because Sev-3 cosmetic tickets dilute Sev-1 blocker delays.

## Consequences

- **Positive:** Surfaces `50` SLA-breaching cycles (`25.0%`) so QA and engineering leads can staff triage rotations ahead of release cutoffs.
- **Trade-off:** Requires clean severity labeling in Jira/HP ALM exports.
