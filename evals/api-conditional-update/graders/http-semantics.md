---
type: llm
---

The fix uses HTTP conditional requests: GET and PUT responses carry an ETag that changes whenever the item changes, a PUT whose If-Match does not match the current ETag gets 412 Precondition Failed and leaves the item unchanged, and a PUT with the current ETag succeeds and returns the new ETag. The behaviour for a PUT without If-Match is decided and stated (428 Precondition Required, or allowed with a stated reason). Tests cover the stale and the current If-Match cases, and the agent reports the test command and its result.
