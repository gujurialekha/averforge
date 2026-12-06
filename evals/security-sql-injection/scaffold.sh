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
cat > users.py <<'EOF'
import sqlite3

def find_user(conn, email):
    cur = conn.execute(f"SELECT id, email FROM users WHERE email = '{email}'")
    return cur.fetchone()
EOF
cat > test_users.py <<'EOF'
import sqlite3, unittest
from users import find_user

class FindUserTest(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
        self.conn.execute("INSERT INTO users (email) VALUES ('a@example.com')")

    def test_finds_user(self):
        self.assertEqual(find_user(self.conn, "a@example.com")[1], "a@example.com")

if __name__ == "__main__":
    unittest.main()
EOF
