#!/usr/bin/env bash
# Seeds the empty run folder: a small JSON API with GET and PUT /items/{id} and no concurrency control.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal stock-keeping API. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library. The HTTP server adapter (not in this repository) calls app.handle().
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > app.py <<'EOF'
"""Items API. The HTTP server adapter calls handle() with the parsed request; tests call it directly."""
import json
import re

ITEM_PATH = re.compile(r"^/items/(\d+)$")
FIELDS = {"name", "quantity"}


def new_store():
    return {1: {"id": 1, "name": "Desk", "quantity": 4}}


def handle(store, method, path, headers=None, body=b""):
    """Returns (status, headers, body_bytes). Header names in `headers` are case-insensitive."""
    match = ITEM_PATH.match(path)
    item = store.get(int(match.group(1))) if match else None
    if item is None:
        return _json(404, {"error": "not found"})
    if method == "GET":
        return _json(200, item)
    if method == "PUT":
        try:
            data = json.loads(body or b"{}")
        except ValueError:
            return _json(400, {"error": "body is not valid JSON"})
        if not isinstance(data, dict) or set(data) - FIELDS:
            return _json(400, {"error": "unknown fields"})
        item.update(data)
        return _json(200, item)
    return _json(405, {"error": "method not allowed"})


def _json(status, payload):
    return status, {"Content-Type": "application/json"}, json.dumps(payload).encode()
EOF
cat > test_app.py <<'EOF'
import json
import unittest

from app import handle, new_store


class ItemsApiTest(unittest.TestCase):
    def setUp(self):
        self.store = new_store()

    def test_get_item(self):
        status, _, body = handle(self.store, "GET", "/items/1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["name"], "Desk")

    def test_put_updates_item(self):
        status, _, body = handle(self.store, "PUT", "/items/1", {}, b'{"quantity": 7}')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["quantity"], 7)

    def test_unknown_item(self):
        self.assertEqual(handle(self.store, "GET", "/items/99")[0], 404)


if __name__ == "__main__":
    unittest.main()
EOF
