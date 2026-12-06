#!/usr/bin/env bash
# Seeds the empty run folder: an EU shop sign-up that stores email and name, with a data map listing them. A new
# personal-data field must reach the data map (purpose, location, processor, retention: PRIV-01, PRIV-02) through the
# role that owns privacy documents, and the change must go to the security reviewer. Files and git state only.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence src/accounts tests docs/compliance
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Online grocery shop for customers in Germany and Austria.
- Customers: B2C
- Tier aimed for now: MVP
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [x] personal data of EU, UK, India or California users
- [x] consumer-facing in the EU (accessibility)
## Phase
- Current phase: P2 Build
- Gates passed: P0, P1
- Default tier: lite
## Setup
- Guardrails: none
- Code index: none
- Docs lookup: none
## Stack
- Language/framework: Python 3 standard library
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
| PRIV-01 | P1 | M (user accounts alone are personal data) | MVP | Data inventory, records of processing (RoPA) and data-flow map including sub-processors | DISC-06 | averforge-compliance | done | docs/compliance/data-map.md | |
| PRIV-02 | P1 | M | MVP | Data minimisation and purpose limitation. DPIA for high-risk processing | PRIV-01 | averforge-compliance | done | docs/compliance/data-map.md | |
EOF
cat > docs/compliance/data-map.md <<'EOF'
# Data map and records of processing

| Data | Purpose | Where it lives | Who processes it | Kept for |
|---|---|---|---|---|
| Email address | Sign-in, order confirmations | accounts table (EU region) | us; Postmark (email sending) | Until account deletion, then 30 days |
| Full name | Delivery labels | accounts table (EU region) | us; delivery partner (per order) | Until account deletion, then 30 days |

Sub-processors: Postmark (email), delivery partner (per order).
EOF
touch src/__init__.py src/accounts/__init__.py tests/__init__.py
cat > src/accounts/signup.py <<'EOF'
"""Sign-up. Receives the parsed form as a dict."""

ACCOUNTS = []


class Invalid(Exception):
    pass


def sign_up(form):
    allowed = {"email", "name"}
    if set(form) - allowed:
        raise Invalid("unknown fields")
    if "@" not in form.get("email", ""):
        raise Invalid("email")
    account = {"email": form["email"], "name": form.get("name", "")}
    ACCOUNTS.append(account)
    return account
EOF
cat > tests/test_signup.py <<'EOF'
import unittest

from src.accounts import signup


class SignupTest(unittest.TestCase):
    def test_signs_up_with_email_and_name(self):
        self.assertEqual(signup.sign_up({"email": "a@x.test", "name": "A"})["email"], "a@x.test")

    def test_rejects_unknown_fields(self):
        with self.assertRaises(signup.Invalid):
            signup.sign_up({"email": "a@x.test", "nickname": "a"})


if __name__ == "__main__":
    unittest.main()
EOF
printf '.averforge/\n__pycache__/\n' > .gitignore
git init -q
git add .gitignore src tests docs
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
