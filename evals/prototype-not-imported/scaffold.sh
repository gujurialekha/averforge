#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence tests
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Name autocomplete for an internal directory.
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
cat > autocomplete.py <<'EOF'
def suggest(names, prefix, limit=10):
    """The first `limit` names starting with `prefix`, in sorted order."""
    return sorted(n for n in names if n.startswith(prefix))[:limit]
EOF
: > tests/__init__.py
cat > tests/test_autocomplete.py <<'EOF'
import unittest

from autocomplete import suggest


class SuggestTest(unittest.TestCase):
    def test_prefix_in_order(self):
        self.assertEqual(suggest(["bob", "ann", "anna"], "an"), ["ann", "anna"])
EOF
