---
name: averforge-design
description: Software architecture, technology selection, and documentation rules covering ADRs, C4 diagrams, modular monolith vs microservices, multi-tenancy and decomposition decisions, stack and database selection, open-source licence risk, and codebase architecture assessment. Use when choosing a tech stack or data store, designing system architecture, writing an ADR or HLD/LLD, deciding how to split a service, or documenting an existing codebase. Not for threat models (averforge-security), endpoint-level API rules (averforge-backend) or product requirements (averforge-plan).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "low"
  review-by: "2027-06-30"
---

# Architecture

## Used on its own
Without the averforge skill, apply these rules to the decision or document in front of you, and write ADRs to `docs/adr/`. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own ARCH, STACK and DOC, except DOC-03 (backend), DOC-04 (operations) and DOC-07 (compliance). Detail:
- [references/ARCH.md](references/ARCH.md): C4 diagrams, ADRs, modular monolith and extraction, tenancy model, events, outbox and sagas
- [references/STACK.md](references/STACK.md): choosing a stack: evaluation matrix, novelty budget, licences, support runway, compute model
- [references/DOC.md](references/DOC.md): READMEs and onboarding, design docs, docs as code, enforced standards
- [references/data-store-selection.md](references/data-store-selection.md): choosing a data store, using several stores, the DEC-04 ADR
- [references/project-structure.md](references/project-structure.md): layout, module boundaries, the cross-cutting foundation and the `Architecture check:` command
- Templates: [templates/adr.md](templates/adr.md), [templates/hld.md](templates/hld.md), [templates/lld.md](templates/lld.md), [templates/as-is.md](templates/as-is.md) (assess: the existing system, every fact cited `path:line`)

## How to work

1. **Read the product brief and NFR scenarios** before proposing anything, and `docs/domain/glossary.md` and `rules.md` when they exist: names in the design use the glossary's exact terms, and each business rule gets a place that enforces it.
2. **Write an ADR for every decision that is expensive to reverse,** from [templates/adr.md](templates/adr.md), and keep the index `docs/adr/README.md` current.
   - Follow the repo's existing ADR style if it has one.
   - Never edit an accepted ADR. Supersede it with a new one; the old one changes only `Status:` and `Superseded by:`.
3. **Size the design documents to the tier.**
   - Lite: ADRs only.
   - Standard and Enterprise: `docs/architecture/hld.md` from [templates/hld.md](templates/hld.md), with C4 level 1 and level 2 in Mermaid. Add level 3 only where a part is genuinely complex.
   - An LLD from [templates/lld.md](templates/lld.md) only when a Standard or Enterprise task adds a module, a public interface, a state machine or a schema change.
4. **For each decision, give the master:**
   - two or three options;
   - a recommended default;
   - when you would deviate;
   - the reversal cost.

   The user chooses. You record the choice.
5. **Write a failure-mode table for each external dependency:** timeout, retry policy, fallback and owner.

## Defaults, and when to deviate

- **Decomposition.** A modular monolith with enforced module boundaries.
  - Extract a service only for an independent scaling profile, separate team ownership, a compliance boundary or a different runtime.
- **Tenancy** (decide it only when the app is multi-tenant; a single-tenant app skips this).
  - Pooled infrastructure, with `tenant_id` on every tenant-owned row.
  - Isolation enforced in the data-access layer, plus a database backstop where the engine supports one.
  - A tenant-to-deployment mapping from day one.
  - Silo or stamp deployments only for tenants who need them.
- **Data store.** Managed relational, unless the data is clearly non-relational at scale.
- **Compute.** The lowest-operations option that meets the NFRs: PaaS, then containers, then Kubernetes. Kubernetes only once there are many services, several teams and a platform owner.
- **Events.** Name the pattern you mean: notification, state transfer, event sourcing or CQRS. Use an outbox for "write, then publish".
- **Stack choices.**
  - Score each option on:
    - team skill;
    - hiring;
    - ecosystem;
    - operations burden;
    - licence;
    - security record;
    - availability as a managed service;
    - exit cost.
  - Spend no more than about three "innovation tokens".
  - Record non-OSI licences (BUSL, SSPL, AGPL) as a risk in the ADR.
  - Pick versions whose support outlasts your upgrade cadence.

## Threat model

You also own the threat-model kickoff (DISC-10 and SEC-01), using the security skill.

For each trust boundary, ask:
- What are we building?
- What can go wrong?
- What will we do about it?
- Did we do a good enough job?

Write it to `docs/security/threat-model.md`.

## Documentation

- **README:** local setup is scripted and works in under an hour.
- **Design docs** for significant changes: goals, non-goals, alternatives and trade-offs. Skip the doc when the answer is obvious.
- **Inline comments** explain why, not what. Public or exported functions document their contract (inputs, result, errors, side effects) where the types can't express it.
- **Coding standards** live in formatter and linter config, not in prose.
- **Write ADRs and design docs** to [references/shared/writing.md](references/shared/writing.md).

