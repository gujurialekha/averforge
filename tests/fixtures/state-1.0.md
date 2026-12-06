# Project state

Keep this under 80 lines. The averforge skill reads it at the start of every run and updates it at the end.

## Product
- One-line description: Online shop for a bakery
- Customers: B2C | SMB B2B | enterprise
- Tier aimed for now: MVP | ENT
- Success metric:

## Active triggers
Mark the ones that apply. They turn S items in the checklist into must-dos.
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] B2B customers (organisations, not only individual users)
- [ ] paid plans or usage billing
- [x] card payments
- [ ] free tier, trial or self-serve sign-up
- [ ] personal data of EU, UK, India or California users
- [ ] consumer-facing in the EU (accessibility)
- [ ] AI or LLM features
- [ ] enterprise buyers (SSO, audit, DPA, residency)
- [ ] health data, or other regulated data
- [ ] public or partner API
- [ ] mobile or desktop clients
- [ ] user file uploads

## Phase
- Current phase: P2 Build
- Gates passed: G0, G1

## Stack
Decisions live in `docs/adr/`. List the accepted ones here.
- Language/framework: Python 3.12, FastAPI
- Database:
- Hosting/compute:
- Identity:
- Billing:

## Check commands
Confirmed by the user. The build skill runs only these to verify work. One command per line; `verify` re-runs them. Leave a line empty or write `none` if it doesn't apply.
- Tests: pytest -q
- E2E:
- Lint: ruff check .
- Type-check:
- Build:
- Security scan:

## Waivers
Each waiver needs the user's confirmation, an owner and a review date.
| ID | Reason | Owner | Review date |
|---|---|---|---|
| W-01 | No E2E until the checkout exists | product owner | 2027-01-15 |

## Recent decisions
- 2026-11-02: PostgreSQL 16 (docs/adr/0002-database.md)

## Next actions
- 

## Lessons
At most 10, one line each, written only by the averforge skill after the same failure or correction happened twice:
`- YYYY-MM-DD | when <situation> -> do <rule> | evidence: <path or commit>`. Delete a lesson once a test, lint rule, hook or check enforces it.
- 2026-11-20 | when a migration adds a NOT NULL column -> backfill first | evidence: .averforge/evidence/T4/summary.md
