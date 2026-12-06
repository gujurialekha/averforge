# research and prototype

Two ways to learn before deciding. Neither changes application code; both may run while a plan is still under review.

## research
Answers one question from primary sources and writes it down where the ADR or the plan can cite it.
1. **State the question** in one line, and what decision it informs.
2. **Investigate** with read-only explorers (below). Use primary sources only: official documentation, the source code, specifications, release notes, the project's own code. A blog post or an answer site is a lead to a primary source, never the source. Never put code, paths, secrets, customer data or the project's name in an external lookup query.
3. **Write** `docs/research/YYYY-MM-DD-<slug>.md` from [../templates/research.md](../templates/research.md): the question, each claim with its source and the date it was read, what stays unknown, and the ADR or plan it informs. A claim without a source is marked *Unverified* or removed.
4. **Report** the answer first ([writing.md](writing.md)), then the open questions. A decision that follows from it is the user's, recorded in an ADR.

## Parallel investigation
For `research` and `assess`, when the question splits cleanly:
- Up to three read-only explorers, each with one question and the files or sources to start from. Reviewers are never used for this: they stay blind to the plan.
- Each finding cites `path:line` or a URL with the date read.
- You merge them. Where two explorers disagree, put the claims side by side and settle each by re-reading the source yourself; what can't be settled stays an open question.

## prototype
A throwaway that answers one question (will this library do X, how does this layout feel, is this query fast enough).
- **A plan task like any other:** owner a builder, Files only under `prototypes/<slug>/`, at the tier `triage` gives (Standard: a prototype is code). It goes through plan review. Its evidence records `Red: n/a (prototype)`.
- `prototypes/<slug>/README.md` from [../templates/prototype.md](../templates/prototype.md) records the question, how it was tested, the verdict, and **delete** or **promote**.
- **A prototype never satisfies an acceptance criterion** and never ships. `evidence` fails when a diff makes a file outside `prototypes/` import from it.
- **Promotion is its own task:** the code is rebuilt or moved into the product with tests first and a normal review, at the tier `triage` gives. Then the prototype folder is deleted.
