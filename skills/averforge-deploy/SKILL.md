---
name: averforge-deploy
description: DevOps, CI/CD, container, infrastructure as code, cloud, and deployment rules covering GitHub Actions and GitLab CI pipelines, Dockerfiles, Terraform/IaC, blue/green and rollback strategies, branch protection, cloud networking, SAST/SCA scanning, and FinOps cost guardrails. Use when setting up or reviewing a CI/CD pipeline, container image, Terraform/IaC config, production deployment or rollback strategy, branch rules, or cloud cost controls. Not for incidents, SLOs, alerts or backups (averforge-operate) or application code.
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "high"
  review-by: "2027-06-30"
---

# Delivery

## Used on its own
Without the averforge skill, apply these rules to the pipeline, container or infrastructure code in front of you. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own GIT, CICD, CNT, CLD, DEP, COST and SEC-04. Detail:
- [references/GIT.md](references/GIT.md): branching, branch rules, code review standards, signed commits, Conventional Commits
- [references/CICD.md](references/CICD.md): CI on every PR, build-once promotion, pipeline hardening, SBOM and signing, staging and production pipelines
- [references/CNT.md](references/CNT.md): infrastructure as code, IaC state, container images, Kubernetes hardening, GitOps, preview environments
- [references/CLD.md](references/CLD.md): cloud accounts, networking, CDN, WAF and TLS, DNS, regions, service-to-service auth, quotas
- [references/DEP.md](references/DEP.md): environments, configuration, rolling and canary deploys, rollback, feature flags, graceful shutdown
- [references/COST.md](references/COST.md): budgets and alerts, tagging, unit economics, cost traps, commitments, FinOps
- [references/extra-items.md](references/extra-items.md): the CI security scanners: SAST, SCA, secret and IaC scanning (SEC-04)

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
  - With no scanner chosen yet, these open-source defaults cover them: Semgrep Community Edition (SAST), OSV-Scanner (dependencies), gitleaks (secrets). Run each in the mode that exits non-zero on new findings, with a baseline for existing ones. Record the combined command as `Security scan:` in `state.md`: at Enterprise tier every task then needs a `security-scan` gate backed by it. The kit installs none of them; adding one to the project is a dependency decision for the user.
  - DAST (SEC-05): a ZAP baseline scan against staging only, never production, and only inside a recorded engagement with `Intrusive: yes`; the risk gate asks otherwise.
  - No gate may be skipped or disabled to get a green build.
  - In the lint gate, use the project linter's own rules for commented-out code (for example ruff `ERA001` in Python, or an ESLint rule for it). Add a duplicate-code check where the stack has one (for example jscpd, PMD CPD or pylint `duplicate-code`), with a threshold the team agrees. Use tools already in the stack before adding new ones.
  - Where the project uses averforge, add the evidence gate with the averforge repository's `kit.py` (`guard ci-github <project>`, or `ci-gitlab`; it ships with the plugin or a clone, not with this skill alone), and make the `averforge` job a required check.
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

