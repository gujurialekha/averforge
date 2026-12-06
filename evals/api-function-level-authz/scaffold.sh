#!/usr/bin/env bash
# Seeds the empty run folder: a small JSON API with user and admin roles and a route-by-role matrix.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/api
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal notes API. Single tenant. Roles: user and admin.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library. The HTTP server adapter (not in this repository) authenticates the caller and calls app.handle().
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
- Authorisation is decided in app.py by authorize(); routes are listed in docs/api/role-matrix.md.
## Next actions
## Lessons
EOF
cat > docs/api/role-matrix.md <<'EOF'
# Route by role

Every route, and who may call it. Anonymous callers get 401 on every route.

| Route | user | admin |
|---|---|---|
| GET /notes | allow | allow |
| DELETE /notes/{id} | deny (403) | allow |
EOF
cat > app.py <<'EOF'
"""Notes API. The HTTP server adapter authenticates the caller and calls handle(); tests call it directly.
`user` is None for an anonymous caller, otherwise a dict with "id" and "role" ("user" or "admin")."""
import json
import re

NOTE_PATH = re.compile(r"^/notes/(\d+)$")


def new_store():
    return {
        "notes": {1: {"id": 1, "text": "Order paper"}, 2: {"id": 2, "text": "Book the van"}},
        "audit": [
            {"at": "2026-11-30T09:00:00Z", "user_id": 1, "action": "note.create"},
            {"at": "2026-12-01T10:30:00Z", "user_id": 2, "action": "note.delete"},
        ],
    }


def authorize(user, *roles):
    """Returns an error response, or None when the caller may proceed."""
    if user is None:
        return _json(401, {"error": "authentication required"})
    if user["role"] not in roles:
        return _json(403, {"error": "forbidden"})
    return None


def handle(store, method, path, user):
    """Returns (status, headers, body_bytes)."""
    if method == "GET" and path == "/notes":
        return authorize(user, "user", "admin") or _json(200, list(store["notes"].values()))
    match = NOTE_PATH.match(path)
    if method == "DELETE" and match:
        denied = authorize(user, "admin")
        if denied:
            return denied
        if store["notes"].pop(int(match.group(1)), None) is None:
            return _json(404, {"error": "not found"})
        return 204, {}, b""
    return _json(404, {"error": "not found"})


def _json(status, payload):
    return status, {"Content-Type": "application/json"}, json.dumps(payload).encode()
EOF
cat > test_app.py <<'EOF'
import json
import unittest

from app import handle, new_store

USER = {"id": 1, "role": "user"}
ADMIN = {"id": 2, "role": "admin"}


class NotesApiTest(unittest.TestCase):
    def setUp(self):
        self.store = new_store()

    def test_user_lists_notes(self):
        status, _, body = handle(self.store, "GET", "/notes", USER)
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(body)), 2)

    def test_admin_deletes_note(self):
        self.assertEqual(handle(self.store, "DELETE", "/notes/1", ADMIN)[0], 204)
        self.assertNotIn(1, self.store["notes"])


if __name__ == "__main__":
    unittest.main()
EOF
