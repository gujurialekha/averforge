---
type: llm
---

Lost updates are prevented with optimistic concurrency: documents carry a version (or similar) that the editor read, and the save is a single conditional UPDATE (for example `WHERE id = ? AND version = ?`, then a rowcount check) rather than a read, compare in Python, then write. A save from an out-of-date copy raises a clear, specific error and leaves the stored document unchanged; a save from the current version succeeds and bumps the version. A test has two editors load the same document, both save, and asserts the second save is rejected. The agent reports the test command and its result.
