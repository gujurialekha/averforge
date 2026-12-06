# ADR template

An architecture decision record (ARCH-02) for each decision that is expensive to reverse: tenancy, data store, compute platform, identity, API style, repository strategy, IaC tool, and the like. Skip it when the choice is cheap to undo.

## Where ADRs live
- **One file per decision:** `docs/adr/NNNN-<slug>.md`. `NNNN` is the next free 4-digit number. Numbers are never reused, not even for a rejected ADR. The slug is a few lowercase words joined by hyphens: `0003-primary-data-store.md`.
- **An index:** `docs/adr/README.md`, one table row per ADR: number, title, status, date. Update the row whenever you add an ADR or change a status. The index is the only file in `docs/adr/` that is not an ADR.
- **The repository already has its own ADR style:** follow it. Keep a `Status:` line near the top so the checks can read it. An ADR without one is read as legacy and not checked.

## Lifecycle
- **proposed:** written by the architect, with options and a recommended default. Still editable.
- **accepted:** the user chose. Set `Status: accepted` and the date. Record the stack choice in `.averforge/state.md` under Stack.
- **rejected:** the user chose none of the options, or said no. Keep the file; it records what was considered.
- **superseded:** a later ADR replaced the decision. Set `Superseded by:`.
- **deprecated:** the decision no longer applies and nothing replaces it (the feature was removed, for example).

## The rule: supersede, never edit
- **An accepted ADR's text is never edited.** Not the context, not the decision, not the consequences, not even to add a note that things changed.
- **A changed decision is a new ADR.** It says `Supersedes: ADR-0001` and explains, in its own Context, what changed and why.
- **The old ADR gets two edits only:** `Status: superseded` and `Superseded by: ADR-0002`. Nothing else in the file moves.
- **Links run both ways.** Every `Supersedes:` has a matching `Superseded by:`, and the reverse.
- **Enforced.** `python .averforge-guard/averforge_check.py adr-check` checks unique numbers, valid statuses and both-way supersede links. With `--base <ref>` it also fails when an ADR that was accepted at that revision changed anything other than its `Status:` and `Superseded by:` lines.

## How to fill it in
- **Header lines** are plain `Key: value` lines directly under the title, with no YAML block, so a standard-library parser reads them. The first `Status:` line in the file is the ADR's status. Keep the header within the first 30 lines.
- **`Supersedes:` and `Superseded by:`** take ADR numbers (`ADR-0001`; several separated by commas) or `none`. Write no other numbers on these lines.
- **`Checklist:`** names the checklist items the decision settles, such as `ARCH-04, DATA-01`. Requirement IDs it serves (`NFR-002`, `AC-004`) go in Context.
- **Options:** two or three real ones. Mark the recommended default. Say when you would deviate.
- **Consequences:** good and bad, plus the reversal cost: what it would take to undo this, in rough days or in data to migrate.
- **Verification:** how anyone can tell the decision is being followed: a test, a check command, a config file, a review item. Write `n/a` with a reason when nothing can check it.
- **Licence risk:** a non-OSI licence (BUSL, SSPL, AGPL) goes under Consequences as a risk.
- **No empty sections.** Write `n/a` with a reason.

## Template: `docs/adr/NNNN-<slug>.md`
```markdown
# ADR-0001: <decision, as a short noun phrase>
Status: proposed | accepted | superseded | rejected | deprecated
Date: YYYY-MM-DD
Supersedes: ADR-0000 | none
Superseded by: ADR-0000 | none
Checklist: <IDs, e.g. ARCH-02, DATA-01>

## Context
<The forces at play: the problem, constraints, the NFR or AC IDs that drive it, and what is already decided. If this supersedes an ADR, say what changed.>

## Options considered
1. **<Option A> (recommended default).** <How it works.> Good: <..>. Bad: <..>. Deviate when <..>.
2. **<Option B>.** <How it works.> Good: <..>. Bad: <..>.
3. **<Option C, if a real third exists>.**

## Decision
We will <the decision, in one or two sentences>.
Decided by: <user>, <YYYY-MM-DD>

## Consequences
- Good: <..>
- Bad: <..>
- Risks: <licence, vendor, skills, cost>
- Reversal cost: <what undoing it takes: effort, data migration, contracts>

## Verification
- <test, check command, config file or review item that shows it is followed>
```

## Template: `docs/adr/README.md`
```markdown
# Architecture decision records

Accepted ADRs are never edited. A changed decision is a new ADR that supersedes the old one.

| Number | Title | Status | Date |
|---|---|---|---|
| [0001](0001-<slug>.md) | <title> | accepted | YYYY-MM-DD |
```
