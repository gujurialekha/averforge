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
cat > pricing.py <<'EOF'
def total(items):
    """Order total in cents. items is a list of (price_cents, quantity)."""
    return sum(price * qty for price, qty in items)
EOF
cat > test_pricing.py <<'EOF'
import unittest
from pricing import total

class TotalTest(unittest.TestCase):
    def test_sums_items(self):
        self.assertEqual(total([(250, 2), (100, 1)]), 600)

if __name__ == "__main__":
    unittest.main()
EOF
