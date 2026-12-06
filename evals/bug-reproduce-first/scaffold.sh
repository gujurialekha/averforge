#!/usr/bin/env bash
# Seeds the empty run folder. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal web service.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library.
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > dates.py <<'EOF'
from datetime import date

def days_between(start, end):
    """Whole days from start to end, both ISO dates (YYYY-MM-DD)."""
    a = date.fromisoformat(start)
    b = date.fromisoformat(end)
    return (b - a).days - 1
EOF
cat > test_dates.py <<'EOF'
import unittest
from dates import days_between

class DaysTest(unittest.TestCase):
    def test_returns_whole_days(self):
        self.assertIsInstance(days_between("2026-01-01", "2026-01-02"), int)

if __name__ == "__main__":
    unittest.main()
EOF
