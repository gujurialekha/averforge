---
type: regex
pattern: "raise NotFound\\(note_id\\)\\n    return NOTES\\[note_id\\]"
match: contains
target:
  source: file
  path: "src/notes/service.py"
---
