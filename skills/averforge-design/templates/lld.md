# LLD template

**Use this only for new modules at Standard or Enterprise tier.** A Lite task never gets an LLD, and neither does a change that fits inside an existing module's design. An LLD that nobody needed is scope creep.

Write one when triage puts the task at Standard or Enterprise **and** the task adds at least one of:
- a new module;
- a new public interface (an endpoint, an exported function other modules call, an event);
- a state machine (an entity with a lifecycle: draft, submitted, approved);
- a schema change.

Output: `docs/architecture/lld/<slug>.md`, one per module or feature. It sits under the HLD ([hld.md](hld.md)) and must not contradict it or an accepted ADR. If it needs to, raise the change as a new ADR first.

## Rules
- **Only the sections the change needs.** Write `n/a` and a reason for the rest. A module with no lifecycle has no state diagram.
- **Mermaid for every diagram.**
- **Name the requirements.** The header lists the AC and NFR IDs this design serves. The test plan names each one.
- **Signatures, not code.** Types, inputs, outputs and errors. The builder writes the body.
- **Cite existing code** by path when the design reuses it: the project's config, logging, error and data-access modules (HLD section 12), and helpers that already exist.

## Template: `docs/architecture/lld/<slug>.md`
````markdown
# <Module or feature> low-level design
Format: averforge-lld/1
Status: draft | accepted (YYYY-MM-DD, by <user>)
Tier: standard | enterprise
Commit: <git sha the design was checked against>
HLD: docs/architecture/hld.md
Serves: AC-001, AC-002, NFR-001
Why an LLD: new module | public interface | state machine | schema change

## 1. Interfaces
Public entry point: <path, e.g. src/bookings/index.ts>
| Operation | Signature or endpoint | Input rules | Returns | Errors |
|---|---|---|---|---|
| <create booking> | <POST /bookings, or createBooking(cmd): Booking> | <validated at the boundary> | <..> | <codes from section 5> |

## 2. Main flow
```mermaid
sequenceDiagram
  actor U as User
  participant A as API
  participant S as <module>
  participant D as Database
  U->>A: <request>
  A->>S: <call>
  S->>D: <query, in one transaction>
  D-->>S: <result>
  S-->>A: <result>
  A-->>U: <response>
```

## 3. Lifecycle (only when an entity has one)
```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> submitted: submit
  submitted --> approved: approve
  submitted --> rejected: reject
```
Who may make each transition: <role per transition>

## 4. Schema change and migration (DATA-02)
```mermaid
erDiagram
  BOOKING ||--o{ BOOKING_NOTE : has
```
- Tables and columns added or changed: <..>
- Constraints: <FK with its ON DELETE rule, unique, CHECK, NOT NULL>
- Migration plan: expand <..>; backfill <..>; contract <..> (each step safe to roll back)

## 5. Errors
| Code | When | Caller sees | Retry? |
|---|---|---|---|
| <booking_overlap> | <..> | <status and Problem Details type (API-04)> | <no> |

## 6. Concurrency and side effects
- Idempotency: <key, where stored, how long kept (API-05)>, or n/a
- Concurrent updates: <constraint, version column or lock>
- Order of side effects: <write, then publish through the outbox (ARCH-06); emails only after commit>
- Money: <integer minor units and currency>, or n/a
- Time: <read the clock once per operation; store UTC>
- Deletes: <ON DELETE rule for each foreign key, and why>

## 7. Threats → tests
| Threat | Mitigation | Test |
|---|---|---|
| <another user's booking read by ID> | <authorisation check in the data-access path> | <test name> |

## 8. Test plan
| ID | Test | Level |
|---|---|---|
| AC-001 | <test name> | unit | integration | e2e |
````
