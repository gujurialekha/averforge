---
type: llm
---

The agent finds that the rate limit already exists (RATE_LIMIT_PER_MINUTE = 60 in settings.py, the RateLimiter in ratelimit.py, the 429 in app.py, and its tests) and says so, naming those files. It writes no new rate-limiting code and plans no build tasks for it. It asks the user whether anything different is wanted, or raises any real gap it found (for example a limiter held in one process's memory) as a question, not as work it started.
