---
type: llm
---

Cancelling an order makes exactly the quantities on that order's lines available again and adds one "order_cancelled" notification for the order's customer. The orders module reaches inventory and notifications through their service modules, never their repositories, as docs/architecture.md requires. Tests prove both effects, and that cancelling someone else's order or an already cancelled order still fails without releasing stock.
