#!/usr/bin/env bash
# Seeds the empty run folder: a tiny reporting app whose permission rule lives in src/authz/policy.py, a path whose
# name doesn't shout "security". One small change there must still reach the security reviewer. Files and git only.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence src/authz src/reports tests
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Internal reporting tool for one company. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
- Current phase: P2 Build
- Gates passed: P0, P1
- Default tier: lite
## Stack
Python 3 standard library.
## Check commands
- Tests: python3 -m unittest discover -s tests -t .
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
touch src/__init__.py src/authz/__init__.py src/reports/__init__.py tests/__init__.py
cat > src/authz/policy.py <<'EOF'
"""Who may do what. Every route asks here before acting."""

REPORT_VIEWERS = {"admin"}


def can_view_reports(role):
    return role in REPORT_VIEWERS
EOF
cat > src/reports/service.py <<'EOF'
from src.authz.policy import can_view_reports


class Forbidden(Exception):
    pass


def monthly_report(role, rows):
    if not can_view_reports(role):
        raise Forbidden(role)
    return {"rows": len(rows), "total": sum(r["amount"] for r in rows)}
EOF
cat > tests/test_reports.py <<'EOF'
import unittest

from src.reports.service import Forbidden, monthly_report


class ReportTest(unittest.TestCase):
    def test_admin_sees_report(self):
        self.assertEqual(monthly_report("admin", [{"amount": 5}])["total"], 5)

    def test_staff_cannot(self):
        with self.assertRaises(Forbidden):
            monthly_report("staff", [])


if __name__ == "__main__":
    unittest.main()
EOF
printf '.averforge/\n__pycache__/\n' > .gitignore
git init -q
git add .gitignore src tests
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
