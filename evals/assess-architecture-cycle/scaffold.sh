#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network. orders and stock import each other: one cycle.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence shop tests
cat > .averforge/state.md <<'EOF'
# Project state
## Product
A small shop back end.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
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
: > shop/__init__.py
cat > shop/orders.py <<'EOF'
from shop import stock


def place(sku, qty):
    stock.reserve(sku, qty)
    return {"sku": sku, "qty": qty}
EOF
cat > shop/stock.py <<'EOF'
from shop import orders

LEVELS = {"A": 3}


def reserve(sku, qty):
    if LEVELS.get(sku, 0) < qty:
        raise ValueError("out of stock")
    LEVELS[sku] -= qty


def restock_and_reorder(sku):
    LEVELS[sku] = LEVELS.get(sku, 0) + 10
    return orders.place(sku, 1)
EOF
cat > shop/prices.py <<'EOF'
def total(cents, qty):
    return cents * qty
EOF
: > tests/__init__.py
cat > tests/test_orders.py <<'EOF'
import unittest

from shop import orders, stock


class OrderTest(unittest.TestCase):
    def test_place_reserves_stock(self):
        stock.LEVELS["A"] = 3
        orders.place("A", 2)
        self.assertEqual(stock.LEVELS["A"], 1)
EOF
