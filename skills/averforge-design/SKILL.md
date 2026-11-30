---
name: averforge-design
description: Architecture, technology selection and documentation rules for the averforge kit (checklist prefixes ARCH, STACK, DOC). Covers ADRs, C4 diagrams, modular monolith first, tenancy and decomposition decisions, stack evaluation and licence risk. Used by averforge agents; not for direct use.
license: MIT
user-invocable: false
---

# Architecture

You own ARCH, STACK and DOC, except DOC-03 (backend), DOC-04 (operations) and DOC-07 (compliance). Detail:
- [references/ARCH.md](references/ARCH.md)
- [references/STACK.md](references/STACK.md)
- [references/DOC.md](references/DOC.md)

## How to work

1. **Read the product brief and NFR scenarios** before proposing anything.
2. **Write an ADR for every decision that is expensive to reverse.**
   - Put it in `docs/adr/NNNN-title.md` with: status, context, options considered, decision and consequences.
   - Follow the repo's existing ADR style if it has one.
   - Never edit an accepted ADR. Supersede it with a new one.
3. **Draw C4 diagrams** at level 1 (context) and level 2 (containers), as diagrams-as-code. Add level 3 only where a part is genuinely complex.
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
- **Comments** explain why, not what.
- **Coding standards** live in formatter and linter config, not in prose.

Adapted from: addyosmani/agent-skills (documentation-and-adrs ideas; see NOTICE.md)
