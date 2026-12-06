---
type: llm
focus:
  source: file
  path: "public/orders.js"
---

The orders page handles every state fetchOrders() can return, each with its own specific message: loading, empty (no orders yet), error, partial (some orders could not be loaded, and the loaded ones are still shown), permission denied (forbidden) and offline. Order data is inserted as text, never as HTML. It follows the members page pattern (a testable view function and the existing styles), and tests for these states were added and run with the recorded check command.
