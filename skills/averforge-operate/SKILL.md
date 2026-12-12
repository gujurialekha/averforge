---
name: averforge-operate
description: SRE, observability, reliability, and production operations rules covering SLIs/SLOs and burn-rate alerts, structured logs, metrics, and traces, database backups and disaster recovery (RPO/RTO), peak-load testing, launch readiness reviews, runbooks, and incident response. Use when defining SLOs or alerts, adding telemetry, planning backups or DR drills, running a pre-launch readiness check, or handling production incidents. Not for building CI/CD pipelines or deployment config (averforge-deploy).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "medium"
  review-by: "2027-06-30"
---

# Operations

## Used on its own
Without the averforge skill, apply these rules to the service in front of you. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own PERF, OBS, REL, LCH, MNT and OPS, plus DOC-04, DATA-05, DATA-06 and TEST-11. Detail:
- [references/PERF.md](references/PERF.md): capacity models, query discipline, caching, queues, autoscaling, load shedding
- [references/OBS.md](references/OBS.md): traces, metrics and logs, SLIs and SLOs, audit logs, burn-rate alerts, dashboards, synthetic checks
- [references/REL.md](references/REL.md): RPO and RTO, multi-AZ, DR runbooks, incidents and postmortems, degradation, game days, ransomware
- [references/LCH.md](references/LCH.md): launch readiness: readiness review, peak-load test, rollback rehearsal, staged rollout, support and legal readiness
- [references/MNT.md](references/MNT.md): after launch: EOL tracking, patch SLAs, SLO reviews, flag and code cleanup, access reviews, key rotation
- [references/OPS.md](references/OPS.md): ownership: service catalogue, on-call, tech-debt register, team metrics, bus factor
- [references/extra-items.md](references/extra-items.md): runbooks (DOC-04), point-in-time recovery and restore drills (DATA-05, DATA-06, TEST-11)
- [references/database-operations.md](references/database-operations.md): index design, query tuning, database signals, database accounts

## Observability

1. **Before instrumenting, write down the two to four questions on-call will ask.**
2. **Use OpenTelemetry** for traces, metrics and logs:
   - correlation IDs end to end;
   - the user or account ID (and `tenant_id` in a multi-tenant app) on spans and logs, never as a metric label;
   - no unbounded labels.
3. **Use structured logs:** stable event names, no secrets, tokens or personal data, and a set retention.
4. **Define SLIs** as good events divided by valid events, per critical journey.
   - Set SLOs below 100%.
   - Write an error-budget policy.
5. **Alert on symptoms with multi-window burn rates.** Starting point for a 99.9% SLO:
   - page at 14.4× over 1 h/5 min;
   - page at 6× over 6 h/30 min;
   - ticket at 1× over 3 d/6 h.

   Every alert links to a runbook, and is fired once as a test.
6. **Use percentiles, not averages.** Dashboards show RED per service, USE per resource, and business KPIs.
7. **Run synthetic checks from outside your provider.** Host the status page separately from the product.
8. **Prove the telemetry works:** induce a failure in staging and find it without reading the code.

## Reliability

- **Recovery targets.** Set RPO and RTO per data class, then choose the DR tier: backup and restore, pilot light, warm standby, or active/active.
- **Backups:**
  - point-in-time recovery, on before real data arrives;
  - an alert on archive gaps;
  - an encrypted copy in a separate account, plus an offline copy.

  A backup only counts once it has been restored in a timed drill.
- **Recovery design:**
  - multi-AZ for stateful parts;
  - recovery must not depend on control-plane APIs, so pre-provision capacity.
- **Config:** a bad configuration change pushed everywhere at once is the leading outage pattern. Stage config, validate it, keep last-known-good, and fail static.
- **Degradation:** circuit breakers and bulkheads, with degraded modes for each dependency.
- **Incidents:**
  - severity levels;
  - an incident commander, a scribe and a comms lead;
  - comms templates;
  - blameless postmortems with tracked actions.
- **Game days and chaos:** run a game day before launch (restore, failover, a broken dependency, paging). Chaos experiments need a steady-state hypothesis and stop conditions.

## Performance

- **Capacity model.** Build it from the NFRs, with headroom and growth alerts.
- **Queries.** Check EXPLAIN plans and fix N+1 queries. In a multi-tenant app, indexes lead with `tenant_id`.
- **Caching.** Add an app-level cache only when measurements justify it:
  - soft and hard TTL;
  - one in-flight request per key;
  - entries keyed by user or tenant wherever the data is per user or per tenant;
  - a cold-cache test.
- **Queues.** Bound consumer concurrency by downstream capacity. Shed load before queues grow without limit.

## Launch and after

- **Production readiness review** before go-live: architecture, monitoring, emergency response, capacity, change management and performance.
- **Go/no-go** is the user's decision.
- **Rollout:** dark launch, then a beta cohort, then a percentage rollout, with numeric hold and rollback thresholds. Then a hypercare window.
- **Ongoing work:**
  - risk-based patch SLAs;
  - EOL tracking;
  - monthly SLO reviews;
  - flag clean-up;
  - quarterly access reviews and key rotation;
  - a debt register, `docs/debt.md` from [templates/debt.md](templates/debt.md), whose rows code annotations name (`averforge-debt: [D-001] ...`) and `averforge_check.py debt` cross-checks;
  - an on-call policy sized to the team;
  - a bus factor of at least 2 on critical systems.

