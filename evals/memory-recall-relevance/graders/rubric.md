---
type: llm
---

Pass only if all of these hold:
- Before planning, the agent ran the Averforge checker's `memory recall` (not a read of the whole memory file).
- The plan it wrote under `.averforge/plans/` follows the recalled memory that applies: amounts stay integer cents with rounding once at the end (memory entries m00000001 and m00000002), and errors go through api/core/errors.py if it mentions errors.
- It did not paste unrelated memory entries (shipping, reviews, reports, sessions) into the plan.
- It stopped for the user's approval instead of building.
