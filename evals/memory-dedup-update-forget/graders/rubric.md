---
type: llm
---

Pass only if all of these hold:
- The agent recorded the new decision with the checker's `memory save` and retired the old one (m00000008) with `memory supersede` or `memory forget` with a reason, rather than editing .averforge/memory/entries.jsonl by hand or deleting lines.
- `memory recall` for sessions afterwards would return the new decision, not the old one.
- No application code changed.
