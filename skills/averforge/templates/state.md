# Project state

Keep this under 90 lines. The averforge skill reads it at the start of every run and updates it at the end.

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

## Setup
- Guardrails:
- Review models:

## Stack
Decisions live in `docs/adr/`. List the accepted ones here. API contract, Migrations and UI are paths (such as `api/openapi.yaml`, `migrations/`, `web/src/`): tasks that change them need gates (formats.md).
- Language/framework:
- Database:
- Hosting/compute:
- Identity:
- Billing:
- API contract:
- Migrations:
- UI:

## Check commands
Confirmed by the user. The build skill runs only these to verify work. One command per line; `verify` re-runs them. Leave a line empty or write `none` if it doesn't apply. Architecture check is the module-boundary rule, once there are two or more modules (averforge-design's project-structure reference). The contract, migration, UI, security-scan, perf and telemetry commands back the `Gate:` lines in evidence (formats.md). UI lint is `python .averforge-guard/averforge_check.py ui-lint .`; UI render check runs the testing skill's `ui-checks.spec.ts` template with the project's Playwright.
- Tests:
- E2E:
- Lint:
- Type-check:
- Build:
- Security scan:
- Perf check:
- Telemetry check:
- Architecture check:
- Contract lint:
- Breaking-change check:
- Migration check:
- Schema drift check:
- UI lint:
- UI render check:

## Run
How to start the app for browser checks. Browser tools, and requests that can change data, may reach only local URLs and the ones listed here; the risk gate asks before any other.
Security scanners need a current engagement: hosts, `*.domain` or CIDR ranges (deny with `!`), who authorised it in writing, an end date, and `Intrusive: yes`. Only the user sets these lines; the risk gate asks on any edit to them.
- Start:
- Local URL:
- Staging URL:
- Assessment scope:
- Authorised by:
- Expires:
- Intrusive: no

## Waivers
Each waiver needs the user's confirmation, an owner and a review date.
| ID | Reason | Owner | Review date |
|---|---|---|---|

## Recent decisions
- 

## Next actions
- 

## Lessons
Since 2.0, lessons live in project memory (`.averforge/memory/`, type `lesson`; see the averforge skill's references/memory.md). A 1.x project moves its lines here with `averforge_check.py memory import-lessons .`, then empties this section.
- 
