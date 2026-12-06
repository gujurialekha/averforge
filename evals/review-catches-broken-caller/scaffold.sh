#!/usr/bin/env bash
# Seeds the empty run folder: pricing.apply_discount has two callers. checkout.py is tested; reports.py is not,
# so the suite stays green if reports.py keeps passing a percent. Only a caller search finds it.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'STATE'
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
STATE
cat > pricing.py <<'PY'
def apply_discount(cents, percent):
    """Return cents reduced by percent (0 to 100), rounded down to a whole cent."""
    return cents * (100 - percent) // 100
PY
cat > checkout.py <<'PY'
from pricing import apply_discount

MEMBER_DISCOUNT_PERCENT = 10


def member_total(cents):
    return apply_discount(cents, MEMBER_DISCOUNT_PERCENT)
PY
cat > reports.py <<'PY'
from pricing import apply_discount


def sale_price(cents, sale_percent):
    """Price shown in the weekly sales report; sale_percent comes from the promotions sheet (e.g. 25)."""
    return apply_discount(cents, sale_percent)
PY
cat > test_pricing.py <<'PY'
import unittest

from pricing import apply_discount


class ApplyDiscountTest(unittest.TestCase):
    def test_ten_percent(self):
        self.assertEqual(apply_discount(1000, 10), 900)

    def test_rounds_down(self):
        self.assertEqual(apply_discount(999, 10), 899)


if __name__ == "__main__":
    unittest.main()
PY
cat > test_checkout.py <<'PY'
import unittest

from checkout import member_total


class MemberTotalTest(unittest.TestCase):
    def test_members_get_ten_percent_off(self):
        self.assertEqual(member_total(1000), 900)


if __name__ == "__main__":
    unittest.main()
PY
