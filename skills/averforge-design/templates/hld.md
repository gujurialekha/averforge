# HLD template

The high-level design ties the PRD to the ADRs, diagrams and checks. Output: `docs/architecture/hld.md` in the project.

## Sized by tier
- **Lite:** no HLD. Record any hard-to-reverse choice as an ADR and move on.
- **Standard:** the sections marked **S** below. About 300 lines at most.
- **Enterprise:** every section, **S** and **E**.
- **A small change to an existing HLD** updates the affected sections and the `Commit:` line. It does not rewrite the document.

| # | Section | S | E |
|---|---|---|---|
| 0 | Header | ✓ | ✓ |
| 1 | Scope and goals | ✓ | ✓ |
| 2 | Context (C4 level 1) | ✓ | ✓ |
| 3 | Containers (C4 level 2) | ✓ | ✓ |
| 4 | Quality attributes → tactics | ✓ | ✓ |
| 5 | Key decisions | ✓ | ✓ |
| 6 | Data model | ✓ | ✓ |
| 7 | Interfaces | ✓ | ✓ |
| 8 | Failure modes | ✓ | ✓ |
| 9 | Security | ✓ | ✓ |
| 10 | Deployment view | | ✓ |
| 11 | Capacity and cost | | ✓ |
| 12 | Code layout and foundation | ✓ | ✓ |
| 13 | Gaps and open questions | ✓ | ✓ |

## Rules
- **Section numbers are fixed.** Other documents and checks point at them (section 4 holds the NFR mapping). Drop an Enterprise-only section at Standard; don't renumber.
- **Mermaid for every diagram.** No images, no other diagram tools.
- **Every NFR in the PRD appears in section 4**, or is listed there as `n/a` with a reason.
- **Verified means a named check.** "How verified" names a test, a check command, a drill or a review item. "Monitoring" alone is not a verification.
- **No empty sections and no padding.** Write `n/a` and a reason. Don't restate the PRD; link to it.
- **Cite, don't describe.** Containers and foundation items name their source path once code exists.
- **Decisions live in ADRs** ([adr.md](adr.md)). The HLD links to them and does not repeat their reasoning.
- **Keep it current.** Update `Commit:` to the HEAD you checked against whenever you change the HLD.

## Template: `docs/architecture/hld.md`
````markdown
# <System> high-level design
Format: averforge-hld/1
Status: draft | accepted (YYYY-MM-DD, by <user>)
Tier: standard | enterprise
Commit: <git sha the design was checked against>
Source PRD: docs/product/prd.md

## 1. Scope and goals
- Outcome: <one line, link to the PRD outcome>
- Requirements served: AC-001, AC-002, NFR-001, ...
- Non-goals: <..>

## 2. Context (C4 level 1)
```mermaid
flowchart LR
  user([User: <role>]) -->|uses, HTTPS| sys[<System>]
  sys -->|sends email| mail[(<Email provider>)]
```
- Actors: <who, and what they do>
- External systems: <name: purpose, data shared>

## 3. Containers (C4 level 2)
```mermaid
flowchart LR
  user([User]) -->|HTTPS| web[Web app: <framework>]
  web -->|JSON/HTTPS| api[API: <framework>]
  api -->|SQL| db[(Database: <engine>)]
  api -->|enqueue| jobs[Worker: <runtime>]
  jobs -->|SMTP/API| mail[(Email provider)]
```
| Container | Responsibility | Technology | Source path |
|---|---|---|---|
| <name> | <one line> | <..> | <path, or "planned"> |

## 4. Quality attributes → tactics
| NFR | Tactic | Component | ADR | How verified |
|---|---|---|---|---|
| NFR-001 | <e.g. index on (room_id, start); cache list page 60 s> | api, db | adr/0002-<slug>.md | <load test: p95 < 300 ms at 50 rps> |
| NFR-002 | <e.g. daily backup plus point-in-time recovery> | db | adr/0003-<slug>.md | <quarterly restore drill measuring RPO and RTO> |
| NFR-00n | n/a | | | <reason> |

## 5. Key decisions
| Decision | ADR | Status | Register row |
|---|---|---|---|
| <primary data store> | adr/0001-<slug>.md | accepted | <DEC-xx or n/a> |

## 6. Data model
```mermaid
erDiagram
  ROOM ||--o{ BOOKING : has
  PERSON ||--o{ BOOKING : makes
```
- Core entities and ownership: <entity: owning module>
- Tenancy key: <tenant_id on every tenant-owned table, or "single-tenant: n/a">

## 7. Interfaces
- API contract: <api/openapi.yaml>
- Events: <name: producer → consumers, pattern: notification | state transfer | event sourcing | CQRS (ARCH-05)>, or n/a
- Scheduled jobs: <name, schedule, container>, or n/a

## 8. Failure modes (ARCH-11)
| Dependency | Timeout | Retry policy | Fallback or degraded mode | Owner |
|---|---|---|---|---|
| <dependency> | <..> | <one layer only, attempts, backoff> | <..> | <..> |

## 9. Security
- Trust boundaries: <browser ↔ API, API ↔ database, API ↔ third parties>
- Threat model: docs/security/threat-model.md
- Authentication and authorisation: <approach, ADR link>
- Sensitive data: <classes and where they are stored>

## 10. Deployment view (Enterprise)
- Environments: <dev, staging, prod, and parity notes>
- Regions and DR tier: <..> (DEC-11, REL-01)
- Release strategy: <rolling | blue/green | canary>

## 11. Capacity and cost (Enterprise)
| Quantity | Estimate | Source |
|---|---|---|
| <peak requests per second> | <..> | <PRD, analytics, assumption> |

## 12. Code layout and foundation
- Framework and conventional layout: <framework>, layout from <link to the framework's docs or generator>
- Modules: <name: public entry point path>; ...
- Architecture check: <command recorded in .averforge/state.md, or none and why>

Built once by the walking skeleton; later tasks use these and never add a second one. Include a row only when its trigger applies; otherwise write "n/a" and the reason.

| Concern | Checklist | Applies when | Location |
|---|---|---|---|
| Config loader, validated at startup | DEP-02 | always | <path> |
| Logging and telemetry setup | OBS-01, OBS-02 | always | <path> |
| Central error handler | SEC-08 | always | <path> |
| Request context: correlation ID, plus tenant when multi-tenant | SAAS-02 | a server handles requests | <path> |
| Authorisation policy point | IAM-09 | users have roles or own data | <path> |
| Data-access module | SAAS-03 | the app has a database | <path> |
| Adapters, one per integration | INT-02 | an external service is called | <path> |

## 13. Gaps and open questions
- Gap: <what is unknown, and what would settle it>
- Awaiting the user: <decision, options, recommendation>
````

The layout and foundation rules are in [../references/project-structure.md](../references/project-structure.md).
