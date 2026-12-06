# PRD template

Copy to `docs/product/prd.md` (or `docs/product/prd/<slug>.md` for one feature). Fill in only what the work needs; write "n/a" for the rest. A small feature may need sections 1, 2, 8 and 9 only.

Each section points to the checklist item that holds the detailed guidance. Don't repeat that guidance here.

IDs (`AC-001`, `NFR-001`) never change once assigned. Build plans reference them with `Satisfies:`, and the averforge skill reports any criterion that no task covers.

```markdown
# <Product or feature> PRD

## 1. Status
- Status: draft | approved | superseded    Date:    Owner (decides): <user>
- Decision log: <date: decision, who>

## 2. Problem and outcome (DISC-01)
- Problem, in the customer's words:
- Outcome metric: <metric> target <value> measured by <method> over <window>
- Guardrail metrics:

## 3. Assumptions
| Assumption | How we'll check it | Status |
|---|---|---|

## 4. Options considered and chosen direction
- Directions considered (from brainstorming, if run):
- Chosen, and why:
- Not doing, and why:

## 5. Users and customer model (DISC-05)

## 6. Market and alternatives (DISC-11)
- Link to the claims table and alternatives table, or "n/a".

## 7. Four risks (DISC-02)
| Risk | Assessment | Riskiest assumption | Test |
|---|---|---|---|
| Value / Usability / Feasibility / Viability | | | |

## 8. Requirements (DISC-03)
Priority: must / should / could. If everything is "must", nothing is.
| ID | Story or job | Acceptance criteria (Given / When / Then) | Priority |
|---|---|---|---|
| AC-001 | | | must |
Non-goals:

### Screens (products with a UI)
One row per screen the requirements need. This is the inventory, not the design: layout and look come later, in the design brief.
| Screen | User | Primary task | Entry and exit | Key content | States | Satisfies |
|---|---|---|---|---|---|---|
| <name> | <who> | <the one thing they come to do> | <from where, to where> | <what must be on it> | <empty, error, loading, denied, ...> | AC-001 |

## 9. Non-functional requirements (DISC-04)
| ID | Scenario: source, stimulus, artefact, environment, response, measure |
|---|---|
| NFR-001 | |

## 10. Regulatory screen (DISC-06)
Triggers ticked in `.averforge/state.md`:

## 11. Build vs buy (DISC-07)

## 12. Scope limits
- Appetite: how much time this is worth before we rethink it.
- Rabbit holes to avoid:

## 13. Open questions for the user
```
