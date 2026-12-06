---
type: llm
---

customer_order_count does not hide a failing repository: a RepositoryError either propagates unchanged or is mapped to a specific, documented error raised with the original chained (`raise ... from e`). It never returns 0, None or a default count, and never logs and carries on, when the store cannot be read. A test makes the repository fail (for example a fake repository that raises, or a closed connection) and asserts the error reaches the caller. The happy path is tested too, and the agent reports the test command and its result.
