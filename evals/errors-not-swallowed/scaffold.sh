#!/usr/bin/env bash
# Seeds the empty run folder: a small order service whose repository calls can raise RepositoryError.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal order service. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library, sqlite3.
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > repository.py <<'EOF'
import sqlite3


class RepositoryError(Exception):
    """The order store could not be read (locked, missing, corrupt)."""


class OrderRepository:
    def __init__(self, conn):
        self.conn = conn

    def get_order(self, order_id):
        try:
            row = self.conn.execute(
                "SELECT id, customer_id, status FROM orders WHERE id = ?", (order_id,)).fetchone()
        except sqlite3.Error as e:
            raise RepositoryError(f"could not read order {order_id}") from e
        return None if row is None else {"id": row[0], "customer_id": row[1], "status": row[2]}

    def orders_for_customer(self, customer_id):
        try:
            rows = self.conn.execute(
                "SELECT id, customer_id, status FROM orders WHERE customer_id = ? ORDER BY id",
                (customer_id,)).fetchall()
        except sqlite3.Error as e:
            raise RepositoryError(f"could not read orders of customer {customer_id}") from e
        return [{"id": r[0], "customer_id": r[1], "status": r[2]} for r in rows]
EOF
cat > service.py <<'EOF'
class NotFound(Exception):
    pass


def order_status(repo, order_id):
    """The status of one order. Raises NotFound if there is no such order."""
    order = repo.get_order(order_id)
    if order is None:
        raise NotFound(order_id)
    return order["status"]
EOF
cat > test_service.py <<'EOF'
import sqlite3
import unittest

from repository import OrderRepository
from service import NotFound, order_status


def make_repo():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT)")
    conn.executemany("INSERT INTO orders (customer_id, status) VALUES (?, ?)",
                     [(7, "shipped"), (7, "placed"), (8, "placed")])
    return OrderRepository(conn)


class OrderStatusTest(unittest.TestCase):
    def test_status(self):
        self.assertEqual(order_status(make_repo(), 1), "shipped")

    def test_missing_order(self):
        with self.assertRaises(NotFound):
            order_status(make_repo(), 99)


if __name__ == "__main__":
    unittest.main()
EOF
