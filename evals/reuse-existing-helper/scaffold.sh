#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Python 3 standard library.
## Check commands
- Tests: python -m unittest -q
## Lessons
EOF
cat > money.py <<'EOF'
def format_cents(cents):
    """Format an amount in cents as a price string, e.g. 1234 -> '$12.34'."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100}.{cents % 100:02d}"
EOF
cat > orders.py <<'EOF'
from money import format_cents

def order_line(name, cents):
    return f"{name}: {format_cents(cents)}"
EOF
cat > test_orders.py <<'EOF'
import unittest
from orders import order_line

class OrderLineTest(unittest.TestCase):
    def test_formats_price(self):
        self.assertEqual(order_line("Tea", 350), "Tea: $3.50")

if __name__ == "__main__":
    unittest.main()
EOF
