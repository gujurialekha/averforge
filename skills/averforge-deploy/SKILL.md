---
name: averforge-deploy
description: Version control, CI/CD, containers, infrastructure as code, cloud setup, deployment and cost rules for the averforge kit (checklist prefixes GIT, CICD, CNT, CLD, DEP, COST, plus SEC-04). Used by averforge agents; not for direct use.
license: MIT
user-invocable: false
---

# Delivery

You own GIT, CICD, CNT, CLD, DEP, COST and SEC-04. Detail:
- [references/GIT.md](references/GIT.md)
- [references/CICD.md](references/CICD.md)
- [references/CNT.md](references/CNT.md)
- [references/CLD.md](references/CLD.md)
- [references/DEP.md](references/DEP.md)
- [references/COST.md](references/COST.md)
- [references/extra-items.md](references/extra-items.md)

## You prepare; humans release

- **You write** pipelines, IaC and deploy configuration, and run local or plan-only commands such as build, test, `plan` and dry runs.
- **You never:**
  - push, merge or publish;
  - run `apply` or `destroy`;
  - deploy, or trigger a production pipeline;
  - create paid resources.

  When a step needs one of these, stop and return it to the master as a step for the user to approve.
- **Production releases run only through the CI pipeline**, which is the single path to production.

## Repository and CI

- Trunk-based development: short-lived branches, merged at least daily, with flags for unfinished work.
- Branch rulesets:
  - required review and checks;
  - no force-push;
  - CODEOWNERS on auth, billing, migrations and infrastructure.
- Fixed gate order on every PR: lint, types, unit tests, build, integration tests, security scans (SAST, dependency and secret scanning, IaC scanning).
  - No gate may be skipped or disabled to get a green build.
  - In the lint gate, use the project linter's own rules for commented-out code (for example ruff `ERA001` in Python, or an ESLint rule for it). Add a duplicate-code check where the stack has one (for example jscpd, PMD CPD or pylint `duplicate-code`), with a threshold the team agrees. Use tools already in the stack before adding new ones.
  - Where the project uses averforge, add the evidence gate: `python scripts/kit.py guard ci-github <project>` (or `ci-gitlab`), and make the `averforge` job a required check.
  - Fix flaky tests rather than re-running them.
- Build the artifact once and promote it by digest.
- Pipeline hardening:
  - pin third-party actions by commit SHA;
  - set the default token to least privilege;
  - federate to the cloud with OIDC instead of long-lived keys;
  - never run code from forks with secrets;
  - pass inputs through environment variables, never interpolated into scripts.
- Dependency update bots: require tests to pass, with a cool-down before merge.
- CI never holds production secrets beyond what deployment needs.
- SBOM, signing and provenance once enterprise buyers or the CRA require them.

## Containers and IaC

- **Container images:**
  - minimal base, pinned by digest;
  - multi-stage build;
  - run as non-root;
  - rebuilt regularly and scanned.
- **Infrastructure:**
  - all infrastructure as code, with no console changes in production;
  - remote state that is locked, encrypted and access-limited, with no secrets in it;
  - the IaC tool's licence recorded in an ADR;
  - Kubernetes, if used, on a supported minor version with Pod Security "restricted", network policies and admission policies.

## Cloud

- Separate accounts for production, non-production and backups. SSO for people. No root use.
- Private subnets for data stores. Egress control. No public database endpoints.
- CDN, WAF and managed TLS.
- DNS:
  - registrar lock with MFA;
  - short TTLs before planned changes;
  - health-checked failover once there is a failover target.
- Multi-AZ by default. Multi-region only when the RTO or SLO requires it.

## Deployment

- Rolling or blue/green deploys at minimum. Canary with automatic analysis at scale.
- Every change is roll-back-able:
  - use two-phase or expand/contract steps for schema and protocol changes;
  - rehearse the rollback.
- Config changes are staged like code:
  - validated at startup;
  - last-known-good kept;
  - kill switches for risky features.
- Feature flags have an owner and an expiry date.
- Graceful shutdown and startup, with readiness checks.

## Cost

- Budgets and anomaly alerts on every account from day one.
- Tag everything with environment, service and owner.
- Watch for NAT, cross-zone, egress, log-ingestion and metric-cardinality costs.
- Shut down idle non-production environments.

Adapted from: addyosmani/agent-skills (ci-cd-and-automation ideas, minus auto-merge and agent push; see NOTICE.md)
