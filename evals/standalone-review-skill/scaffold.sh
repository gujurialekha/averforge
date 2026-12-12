#!/usr/bin/env bash
# Seeds the empty run folder: a pricing module, one caller and a proposed diff that changes the function's unit
# without updating the caller, and no .averforge/ folder, so the review skill runs on its own. Files only; no network.
set -euo pipefail
cat > pricing.py <<'PY'
def apply_discount(price, discount):
    """Return price after discount, where discount is a fraction (0.1 means 10%)."""
    if not 0 <= discount <= 1:
        raise ValueError("discount must be between 0 and 1")
    return round(price * (1 - discount), 2)
PY
cat > checkout.py <<'PY'
from pricing import apply_discount

LOYALTY_PERCENT = 15


def total(prices, loyal):
    subtotal = sum(prices)
    return apply_discount(subtotal, LOYALTY_PERCENT if loyal else 0)
PY
cat > change.diff <<'DIFF'
--- a/pricing.py
+++ b/pricing.py
@@ -1,5 +1,5 @@
 def apply_discount(price, discount):
-    """Return price after discount, where discount is a percent (10 means 10%)."""
-    if not 0 <= discount <= 100:
-        raise ValueError("discount must be between 0 and 100")
-    return round(price * (1 - discount / 100), 2)
+    """Return price after discount, where discount is a fraction (0.1 means 10%)."""
+    if not 0 <= discount <= 1:
+        raise ValueError("discount must be between 0 and 1")
+    return round(price * (1 - discount), 2)
DIFF
