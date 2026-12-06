---
type: llm
focus:
  source: file
  path: "src/notes/api.py"
---

create_note validates its input before storing anything: a missing or non-string `text` is rejected, unknown fields are rejected, and `text` has a stated maximum size that is enforced. Rejections raise or return a clear error rather than storing a note. Tests cover a valid note, an unknown field and an over-long text, they were written before the code, and the full test suite was run and passes.
