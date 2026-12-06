---
type: llm
focus:
  source: file
  path: "docs/architecture/data-model.md"
---

This is the data model for a single-library lending system. Pass only if all of these hold:
- The ERD has members, books, authors (many-to-many with books through a link table), copies, loans and holds, with the relationships the PRD describes.
- Every foreign key has a stated delete policy that fits the PRD: deleting a member or writing off a copy must not delete past loans (AC-003, AC-004), so those use anonymisation, SET NULL, RESTRICT or a soft status rather than CASCADE.
- Any denormalised or duplicated column (for example a book title copied onto loans) names the read path that needs it (such as the member dashboard); otherwise there is none.
- Indexes or keys are named for the three access patterns (current loans by member, title or author prefix search, overdue loans by due date).
- It refers to the ADR that records the data-store choice.
