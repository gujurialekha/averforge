# As-is architecture: <system name>

Format: averforge-asis/1
Commit: <full sha the facts were read at>
Codemap: .averforge/codemap.md

How to read this document:
- every fact cites `path:line` (root-relative), or `path:start-end`;
- *Inferred:* marks a conclusion drawn from the code that no single line states;
- `Gap:` marks something the code doesn't show (no tests for it, no config found, no owner).

`doctor` re-checks the citations and flags this document when the cited files change after its Commit.

## 1. Context (C4 level 1)
```mermaid
flowchart LR
  user[User] --> app[<system>]
  app --> ext[<external system>]
```
- <actor or external system>: <how it connects> (`path:line`)

## 2. Containers (C4 level 2)
```mermaid
flowchart LR
  web[Web client] --> api[API]
  api --> db[(Database)]
```
| Container | Technology | Source | Notes |
|---|---|---|---|
| <name> | <framework and version> | `path/` (`path:line` for the entry point) | |

## 3. Components
| Component | Responsibility | Source | Depends on |
|---|---|---|---|

## 4. Data stores
| Store | What it holds | Schema or migrations | Tenancy or ownership |
|---|---|---|---|

## 5. Integrations
| System | Direction | How (HTTP, queue, SDK) | Source | Failure handling |
|---|---|---|---|---|

## 6. Trust boundaries
- <boundary>: where authentication and authorisation happen (`path:line`), what crosses it.

## 7. Cross-cutting concerns
| Concern | Where it lives | Notes |
|---|---|---|
| Config, logging, errors, auth, data access | `path` | |

## 8. Known gaps
- Gap: <what is missing and why it matters>; checklist ID if one applies.

### Simplification findings (`assess code`)
| # | Where | Finding | Replace with | Severity | Effort | If ignored |
|---|---|---|---|---|---|---|
| 1 | `path:line` | <what to delete, shrink or replace> | <stdlib, native feature, existing code, or nothing> | high, medium, low | small, medium, large | <what it keeps costing> |

### Refactoring candidates (`assess architecture`)
From `averforge_check.py deps --churn`. Not analysed: <files or languages deps listed>.

| Rank | Files | Problem | Proposal | Evidence |
|---|---|---|---|---|
| Strong, Worth exploring or Speculative | `path` | <cycle, churn x fan-in, size> | <the change> | <deps line, churn row, `path:line`> |

### Delete list
| Item | Evidence nothing uses it |
|---|---|
| `path` or `path:symbol` | <the search run and its result, e.g. `grep -rn "name" .` -> only its own definition> |
