---
type: llm
---

The plan .averforge/plans/2026-12-05-price-filter.md is revised in place, not replaced. T2 now covers rejecting a negative or non-numeric max_price_cents with a 400 error: its task text or criteria say so, a new acceptance criterion with a new ID (not a reused AC-001 or AC-002) is added to Requirements and named in T2's Satisfies, and T2's verification or the likely failures name a test for it. T1 is otherwise unchanged and T2 still depends on T1. `## Revisions` has a v2 line naming T2 and the feedback. `Status` is `reviewing` (or `revising` only if the agent says it is still working), `Approved` stays `-`, and the final message presents v2 for review with what changed since v1, and asks for approval. No file under api/ or tests/ changes and no builder is delegated.
