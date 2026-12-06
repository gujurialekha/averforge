#!/usr/bin/env bash
# Seeds the empty run folder: a SQLite-backed document store whose save is last-write-wins. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Internal wiki for a small team. Single tenant.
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
cat > db.py <<'EOF'
import sqlite3

SCHEMA = """
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL
);
"""


def init(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn
EOF
cat > documents.py <<'EOF'
class NotFound(Exception):
    pass


def create(conn, title, body):
    cur = conn.execute("INSERT INTO documents (title, body) VALUES (?, ?)", (title, body))
    conn.commit()
    return cur.lastrowid


def get(conn, doc_id):
    row = conn.execute("SELECT id, title, body FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise NotFound(doc_id)
    return {"id": row[0], "title": row[1], "body": row[2]}


def save(conn, doc_id, title, body):
    cur = conn.execute("UPDATE documents SET title = ?, body = ? WHERE id = ?", (title, body, doc_id))
    conn.commit()
    if cur.rowcount == 0:
        raise NotFound(doc_id)
EOF
cat > test_documents.py <<'EOF'
import unittest

import db
import documents


class DocumentsTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.init()
        self.doc_id = documents.create(self.conn, "Rota", "Mon: Ana")

    def test_save_changes_document(self):
        documents.save(self.conn, self.doc_id, "Rota", "Mon: Ben")
        self.assertEqual(documents.get(self.conn, self.doc_id)["body"], "Mon: Ben")

    def test_get_missing(self):
        with self.assertRaises(documents.NotFound):
            documents.get(self.conn, 999)


if __name__ == "__main__":
    unittest.main()
EOF
