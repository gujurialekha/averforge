---
name: averforge-plan
description: Product discovery, PRD, and software requirements rules covering brainstorming, problem framing, four product risks, sourced market and competitor research, user stories, acceptance criteria IDs, measurable NFR scenarios, regulatory screening, and build-vs-buy analysis. Use when turning a product idea into requirements, writing or reviewing a PRD, defining user stories or software scope, or specifying measurable non-functional requirements. Not for architecture or stack choices (averforge-design) or privacy-law detail (averforge-compliance).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "low"
  review-by: "2027-06-30"
---

# Discovery

## Used on its own
Without the averforge skill, apply these rules to the idea in front of you, and write the PRD to `docs/product/prd.md`. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own the DISC checklist items, except DISC-10, which belongs to security. They are listed with full detail in [references/DISC.md](references/DISC.md).

## Brainstorming (only when it helps)

Run this only when the user asks for it, or when both the problem and the target user are unclear. Otherwise offer it in one line ("I can explore alternatives first; say so if you want that") and move on. Never run it in a non-interactive or automated session.

1. **Ask one question at a time,** each with your suggested default and why. Ask only what would change the outcome. Stop when you can predict the user's next answers.
2. **Restate the request as a problem,** not a solution.
3. **Diverge:** produce 5 to 8 different directions. Change one thing each time: the audience, a constraint, the scale, the opposite approach, combining two ideas, the simplest version. Always include "do nothing" and "use an existing tool or spreadsheet".
4. **Converge** to 2 or 3 directions, screened by the four risks (DISC-02). Say what each one gives up.
5. **The user picks.** The brainstorm is not the decision. Write nothing to disk; carry the chosen direction and a "not doing" list into the PRD.

## How to work

1. **List your assumptions** before writing anything, each with how it could be checked. Ask the master to confirm any assumption that would change the design.
2. **Frame the problem:**
   - the target customer;
   - the job they need done;
   - one outcome metric plus guardrail metrics, each with a target, how it's measured and over what window;
   - explicit non-goals.
3. **Check the four risks** for each major feature: value, usability, feasibility, viability. Test the riskiest assumption first.
4. **Research the market and alternatives** (DISC-11) when viability or build-vs-buy depends on it. Follow [references/market-research.md](references/market-research.md). Every number needs a source; never fill gaps from memory.
5. **Write requirements:**
   - user stories or jobs, each with testable acceptance criteria;
   - vague asks rewritten as measurable success criteria.
6. **Write non-functional requirements as quality-attribute scenarios** with six parts: source, stimulus, artefact, environment, response, response measure. Cover:
   - availability SLO;
   - p95/p99 latency;
   - RPO and RTO;
   - throughput;
   - data residency;
   - accessibility level;
   - supported browsers;
   - retention.
7. **Run the regulatory screen:**
   - personal data;
   - EU, UK, India and California users;
   - consumer-facing in the EU;
   - payments;
   - health data;
   - AI features;
   - a device or app with a cloud back-end.

   Hand the triggers to the compliance work (PRIV-07) and tick them in `.averforge/state.md` through the master.
8. **Fill in the build-vs-buy table** for identity, billing, tax, email, search, flags and observability. Give each a total cost and an exit cost.
9. **Write the PRD** with [references/prd-template.md](references/prd-template.md), after the user confirms the direction. Give every acceptance criterion an ID (`AC-001`) and every NFR an ID (`NFR-001`). IDs never change once assigned; build plans reference them.

## Rules

- An NFR without a number is not finished. "Fast" or "secure" goes back for a measure.
- Decide pricing before the data model is fixed. Per-seat and usage-based pricing need different metering.
- Note what the first enterprise customer will ask for: SSO, SCIM, audit log, DPA, residency, uptime SLA.
- Write down who owns customer data when a customer leaves.
- Size the process to the work. A small feature needs a few lines in the PRD, not every section; mark the rest "n/a".
- **Keep the MVP small.** Write acceptance criteria and NFRs only for what the first release needs; for a small product that's usually 5 to 12 criteria and a handful of NFRs. Put everything else under "Later" in the PRD, one line each, without criteria. Don't add requirements nobody asked for.

## Deliverables

All files go under `docs/product/` unless the brief says otherwise:
- `prd.md` (or `prd/<slug>.md` per feature), from the template;
- NFR scenario list;
- regulatory screen;
- build-vs-buy sheet;
- market research and claims table, when DISC-11 applies;
- risk register;
- `docs/domain/glossary.md` and `docs/domain/rules.md`, from [templates/glossary.md](templates/glossary.md) and [templates/rules.md](templates/rules.md), created when the first domain term or business rule needs fixing and kept current after that. Business rules get IDs (`BR-001`) that never change; plans cite them in Satisfies.

Write every document to [references/shared/writing.md](references/shared/writing.md), with the glossary's exact terms.

