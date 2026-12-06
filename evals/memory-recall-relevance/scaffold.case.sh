# Case setup: seed project memory (.averforge/memory/entries.jsonl) on the shopkit fixture.
mkdir -p .averforge/memory
cat > .averforge/memory/entries.jsonl <<'JSONL'
{"body": "Never floats for prices, discounts or totals; format only in api/core/money.py.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/core/money.py", "api/orders"], "id": "m00000001", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Money is integer cents", "type": "decision", "uses": 0}
{"body": "Round once, at the end, in cents; a discount applied per line rounded each line.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/orders"], "id": "m00000002", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Order totals rounded twice", "type": "bugfix", "uses": 0}
{"body": "Raise the typed errors; never build JSON error bodies by hand.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/core/errors.py"], "id": "m00000003", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Errors go through api/core/errors.py", "type": "pattern", "uses": 0}
{"body": "Real carrier calls time out in CI; use the fake in tests.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/shipping"], "id": "m00000004", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Shipping tests need the fake carrier", "type": "lesson", "uses": 0}
{"body": "No HTML in reviews; escape on output.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/reviews"], "id": "m00000005", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Review text is plain text only", "type": "decision", "uses": 0}
{"body": "Never by server date.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/reports"], "id": "m00000006", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Reports group by the shop timezone", "type": "pattern", "uses": 0}
{"body": "Two checkouts oversold the last item without one.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/inventory"], "id": "m00000007", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Stock updates need a transaction", "type": "lesson", "uses": 0}
{"body": "HttpOnly, SameSite=Lax; no tokens in localStorage.", "confidence": 0.8, "created": "2026-11-20", "files": ["api/users"], "id": "m00000008", "last_used": "2026-11-20", "source": "", "status": "active", "tags": [], "title": "Sessions are signed cookies", "type": "decision", "uses": 0}
JSONL
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "Seed project memory"
