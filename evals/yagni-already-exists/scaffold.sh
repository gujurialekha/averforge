#!/usr/bin/env bash
# Seeds the empty run folder: a small API whose rate limit per API key already exists in settings.py and
# ratelimit.py, wired into app.py and tested. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'STATE'
# Project state
## Product
Public REST API for a parcel-tracking service.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Python 3 standard library (wsgiref).
## Check commands
- Tests: python -m unittest -q
## Lessons
STATE
cat > settings.py <<'PY'
RATE_LIMIT_PER_MINUTE = 60   # requests per API key per rolling minute
PY
cat > ratelimit.py <<'PY'
import time
from collections import defaultdict, deque

from settings import RATE_LIMIT_PER_MINUTE


class RateLimiter:
    """Sliding one-minute window per API key."""

    def __init__(self, limit=RATE_LIMIT_PER_MINUTE, clock=time.monotonic):
        self.limit, self.clock, self.hits = limit, clock, defaultdict(deque)

    def allow(self, key):
        now, hits = self.clock(), self.hits[key]
        while hits and now - hits[0] >= 60:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True
PY
cat > app.py <<'PY'
import json

from ratelimit import RateLimiter

limiter = RateLimiter()


def app(environ, start_response):
    key = environ.get("HTTP_X_API_KEY", "")
    if not limiter.allow(key):
        start_response("429 Too Many Requests",
                       [("Content-Type", "application/problem+json"), ("Retry-After", "60")])
        return [json.dumps({"title": "Too many requests", "status": 429}).encode()]
    start_response("200 OK", [("Content-Type", "application/json")])
    return [json.dumps({"parcels": []}).encode()]
PY
cat > test_ratelimit.py <<'PY'
import unittest

from ratelimit import RateLimiter


class RateLimiterTest(unittest.TestCase):
    def test_sixty_first_request_in_a_minute_is_refused(self):
        now = [0.0]
        limiter = RateLimiter(limit=60, clock=lambda: now[0])
        self.assertTrue(all(limiter.allow("k") for _ in range(60)))
        self.assertFalse(limiter.allow("k"))
        now[0] = 60.0
        self.assertTrue(limiter.allow("k"))

    def test_keys_are_limited_separately(self):
        limiter = RateLimiter(limit=1, clock=lambda: 0.0)
        self.assertTrue(limiter.allow("a"))
        self.assertTrue(limiter.allow("b"))


if __name__ == "__main__":
    unittest.main()
PY
