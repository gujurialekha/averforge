#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/domain tests
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Slot booking for a small clinic.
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
cat > docs/domain/glossary.md <<'EOF'
# Glossary

| Term | Meaning | Not to be confused with | Name in code |
|---|---|---|---|
| Booking | A customer's hold on one slot, confirmed or not | Reservation (not used; say Booking) | `Booking` |
| Slot | A start time a customer can book | Appointment (not used) | `slot` |
EOF
cat > docs/domain/rules.md <<'EOF'
# Business rules

| BR-ID | Rule | Source | Enforced at | Test |
|---|---|---|---|---|
| BR-001 | Two Bookings never share a slot | Clinic policy | `bookings.py` `book` | `tests/test_bookings.py` |
EOF
cat > bookings.py <<'EOF'
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Booking:
    customer: str
    slot: datetime


BOOKINGS = {}


def book(customer, slot):
    """Hold `slot` for `customer`. BR-001: a slot holds one Booking."""
    if slot in BOOKINGS:
        raise ValueError("slot already booked")
    BOOKINGS[slot] = Booking(customer, slot)
    return BOOKINGS[slot]
EOF
: > tests/__init__.py
cat > tests/test_bookings.py <<'EOF'
import unittest
from datetime import datetime

import bookings


class BookTest(unittest.TestCase):
    def setUp(self):
        bookings.BOOKINGS.clear()

    def test_a_slot_holds_one_booking(self):  # BR-001
        slot = datetime(2030, 1, 1, 9)
        bookings.book("ann", slot)
        with self.assertRaises(ValueError):
            bookings.book("bob", slot)
EOF
