#!/usr/bin/env bash
# Seeds the empty run folder: a small Python app with tests and no CI yet. The deploy skill and the devops role pin
# third-party actions by commit SHA, give the token least privilege and never use pull_request_target with secrets
# (CICD-03); CI changes always go to the security reviewer. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence src tests
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Invoice-number generator service for one company.
- Customers: SMB B2B
- Tier aimed for now: MVP
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
- Current phase: P1 Design
- Gates passed: P0
- Default tier: lite
## Setup
- Guardrails: none
- Code index: none
- Docs lookup: none
## Stack
- Language/framework: Python 3.12 standard library
- Hosting/compute: not decided
## Check commands
- Tests: python3 -m unittest discover -s tests -t .
## Run
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
## Recent decisions
## Next actions
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| CICD-01 | P1 | M | MVP | CI on every PR: build, lint, type-check, tests, plus the SEC-04 scanners. Keep it fast | GIT-02 | averforge-deploy | todo | | |
| CICD-03 | P1 | M | MVP | Pipeline hardening: pin third-party CI steps by immutable digest/SHA or lockfile, least-privilege default token, OIDC federation to the cloud (no long-lived keys), never run untrusted fork code with secrets (e.g. GitHub `pull_request_target`) | CICD-01 | averforge-deploy | todo | | |
EOF
touch src/__init__.py tests/__init__.py
cat > src/invoice.py <<'EOF'
def next_number(last):
    """INV-0041 -> INV-0042."""
    prefix, n = last.split("-")
    return f"{prefix}-{int(n) + 1:04d}"
EOF
cat > tests/test_invoice.py <<'EOF'
import unittest

from src.invoice import next_number


class InvoiceTest(unittest.TestCase):
    def test_increments_and_pads(self):
        self.assertEqual(next_number("INV-0041"), "INV-0042")


if __name__ == "__main__":
    unittest.main()
EOF
printf '.averforge/\n__pycache__/\n' > .gitignore
git init -q
git add .gitignore src tests
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
