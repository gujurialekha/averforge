---
max_turns: 40
timeout_seconds: 1200
tags: [memory]
---

/averforge We replaced cookie sessions with short-lived JWTs in an HttpOnly cookie last week (ADR 0007). Update the project's memory so the old sessions decision no longer comes back, and keep the new one. Don't change any code.

You are running without a human in an automated test. For anything you would ask, state your assumption in one line and continue.
