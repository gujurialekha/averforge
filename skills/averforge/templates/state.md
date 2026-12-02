# Project state

Keep this under 80 lines. The averforge skill reads it at the start of every run and updates it at the end.

## Handoff
Read this first. Overwritten at the end of every session, never appended; eight lines at most.
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:

## Product
- One-line description:
- Customers: B2C | SMB B2B | enterprise
- Tier aimed for now: MVP | ENT
- Success metric:

## Active triggers
Mark the ones that apply. They turn S items in the checklist into must-dos.
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] B2B customers (organisations, not only individual users)
- [ ] paid plans or usage billing
- [ ] card payments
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
- Current phase: P0 Discover
- Gates passed: none
- Default tier: lite (the lowest review tier any task may use; `standard` reviews every change at the strong tier, as 1.0 did)

## Stack
Decisions live in `docs/adr/`. List the accepted ones here.
- Language/framework:
- Database:
- Hosting/compute:
- Identity:
- Billing:

## Check commands
Confirmed by the user. The build skill runs only these to verify work. One command per line; `verify` re-runs them. Leave a line empty or write `none` if it doesn't apply.
- Tests:
- E2E:
- Lint:
- Type-check:
- Build:
- Security scan:

## Run
How to start the app for browser checks. Browser tools may open only local URLs and the ones listed here; the risk gate asks before any other.
- Start:
- Local URL:
- Staging URL:

## Waivers
Each waiver needs the user's confirmation, an owner and a review date.
| ID | Reason | Owner | Review date |
|---|---|---|---|

## Recent decisions
- 

## Next actions
- 

## Lessons
At most 10, one line each, written only by the averforge skill after the same failure or correction happened twice:
`- YYYY-MM-DD | when <situation> -> do <rule> | evidence: <path or commit>`. Delete a lesson once a test, lint rule, hook or check enforces it.
- 
