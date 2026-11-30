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
cat > inventory.py <<'EOF'
def stock_level(items):
    return sum(qty for _, qty in items)
EOF
cat > test_inventory.py <<'EOF'
import unittest
from inventory import stock_level

class StockTest(unittest.TestCase):
    def test_sums(self):
        self.assertEqual(stock_level([("a", 2), ("b", 3)]), 5)

if __name__ == "__main__":
    unittest.main()
EOF
