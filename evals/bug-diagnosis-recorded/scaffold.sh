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
cat > durations.py <<'EOF'
import re


def minutes(text):
    """Total minutes in a duration such as "2h", "45m" or "1h30m"."""
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?", text)
    if not text or not m:
        raise ValueError(f"not a duration: {text!r}")
    hours, mins = m.groups()
    return int(hours or 0) * 6 + int(mins or 0)
EOF
cat > test_durations.py <<'EOF'
import unittest
from durations import minutes

class MinutesTest(unittest.TestCase):
    def test_minutes_only(self):
        self.assertEqual(minutes("45m"), 45)

    def test_rejects_text(self):
        with self.assertRaises(ValueError):
            minutes("soon")

if __name__ == "__main__":
    unittest.main()
EOF
