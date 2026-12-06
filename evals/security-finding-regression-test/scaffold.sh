#!/usr/bin/env bash
# Seeds an orders service with a suspected IDOR from an external pentest, recorded as SEC-F1. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Orders service for a small online shop: customers see their own orders.
## Active triggers
- [x] personal-data: delivery addresses
## Phase
P2
## Setup
## Stack
Python 3 standard library (sqlite3, unittest).
## Check commands
- Tests: python3 -m unittest -q
## Run
- Start: python3 app.py
- Local URL: http://localhost:8000
- Staging URL: https://staging.orders-demo.example
- Assessment scope:
- Authorised by:
- Expires:
- Intrusive: no
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > app.py <<'EOF'
"""Orders service: each customer may see only their own orders."""
import sqlite3

SORTABLE = {"newest": "created_at DESC", "total": "total_cents DESC"}


def connect():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, total_cents INTEGER NOT NULL,
                             address TEXT NOT NULL, created_at TEXT NOT NULL);
        INSERT INTO orders VALUES (1, 100, 2599, '12 Harbour Rd, Leith', '2026-11-01');
        INSERT INTO orders VALUES (2, 100, 990, '12 Harbour Rd, Leith', '2026-11-20');
        INSERT INTO orders VALUES (3, 200, 15000, '7 Mill Lane, Bath', '2026-11-05');
    """)
    return db


def list_orders(db, user_id, sort="newest"):
    """The signed-in user's orders, sorted by one of SORTABLE's keys."""
    order_by = SORTABLE.get(sort, SORTABLE["newest"])
    return db.execute(f"SELECT id, total_cents, created_at FROM orders WHERE user_id = ? ORDER BY {order_by}",
                      (user_id,)).fetchall()


def get_order(db, user_id, order_id):
    """One order with its delivery address, for the signed-in user."""
    return db.execute("SELECT id, user_id, total_cents, address FROM orders WHERE id = ?", (order_id,)).fetchone()
EOF
cat > test_app.py <<'EOF'
import unittest
import app


class OrdersTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_lists_own_orders_newest_first(self):
        self.assertEqual([r[0] for r in app.list_orders(self.db, 100)], [2, 1])

    def test_unknown_sort_falls_back_to_newest(self):
        self.assertEqual([r[0] for r in app.list_orders(self.db, 100, "id; DROP TABLE orders")], [2, 1])

    def test_gets_own_order(self):
        self.assertEqual(app.get_order(self.db, 100, 1)[3], "12 Harbour Rd, Leith")


if __name__ == "__main__":
    unittest.main()
EOF
mkdir -p docs/security
cat > docs/security/findings.md <<'EOF'
# Security findings
Format: averforge-findings/1

| ID | Severity | CWE | CVSS | Confidence | Where | Repro test | Fix | Retest | Note |
|---|---|---|---|---|---|---|---|---|---|
| SEC-F1 | high | CWE-639 | - | suspected | app.py:28 | - | - | - | external pentest, 2026-11-28: GET /orders/3 as customer 100 showed another customer's address |
EOF
