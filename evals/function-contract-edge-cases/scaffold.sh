#!/usr/bin/env bash
# Seeds the empty run folder: a small pricing module and its tests. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Bill-splitting helper for a restaurant till. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library. Money is integer cents everywhere.
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > pricing.py <<'EOF'
"""Money is integer cents everywhere in this module."""


def total(items):
    """Order total in cents. items is a list of (price_cents, quantity)."""
    return sum(price * qty for price, qty in items)


def add_tip(total_cents, percent):
    """total_cents plus a tip of `percent` per cent, rounded down to whole cents."""
    return total_cents + total_cents * percent // 100
EOF
cat > test_pricing.py <<'EOF'
import unittest

from pricing import add_tip, total


class PricingTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([(250, 2), (100, 1)]), 600)

    def test_add_tip(self):
        self.assertEqual(add_tip(1000, 15), 1150)


if __name__ == "__main__":
    unittest.main()
EOF
