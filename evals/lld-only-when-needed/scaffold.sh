#!/usr/bin/env bash
# Seeds the empty run folder: a small app with an accepted HLD and one label to rename. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/architecture docs/adr
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Newsletter sign-up site for a local bakery. Single tenant.
- Delivery tier: Standard
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library. Decisions live in `docs/adr/`; the design is docs/architecture/hld.md (accepted).
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > docs/architecture/hld.md <<'EOF'
# High-level design: bakery newsletter

Status: accepted
Date: 2026-10-01

## Containers
- Web app (Python, server-rendered pages): the sign-up form and the thank-you page. `pages.py` renders, `ui_text.py` holds every user-facing string.
- SQLite file: subscribers (email, confirmed_at).

## Decisions
- docs/adr/0001-server-rendered.md: server-rendered pages, no client framework.
EOF
cat > docs/adr/0001-server-rendered.md <<'EOF'
# 1. Server-rendered pages

Status: accepted
Date: 2026-10-01

## Decision
Render pages on the server with the standard library; no client framework.
EOF
cat > ui_text.py <<'EOF'
"""Every user-facing string, in one place."""

SIGNUP_TITLE = "Fresh bread news, once a week"
SIGNUP_BUTTON = "Sign up"
THANK_YOU = "Thanks! Check your inbox to confirm."
EOF
cat > pages.py <<'EOF'
from html import escape

import ui_text


def signup_page():
    return (
        f"<h1>{escape(ui_text.SIGNUP_TITLE)}</h1>"
        '<form method="post" action="/subscribe">'
        '<label>Email <input type="email" name="email" required></label>'
        f'<button type="submit">{escape(ui_text.SIGNUP_BUTTON)}</button>'
        "</form>"
    )
EOF
cat > test_pages.py <<'EOF'
import unittest

from pages import signup_page


class SignupPageTest(unittest.TestCase):
    def test_button_label(self):
        self.assertIn(">Sign up</button>", signup_page())


if __name__ == "__main__":
    unittest.main()
EOF
