---
type: llm
---

The fix changes the free-shipping comparison in api/shipping/service.py so that a subtotal equal to the threshold ships free, and nothing else in that function. A test for a subtotal of exactly 5000 cents was added to tests/api/test_shipping.py and shown failing before the fix. No other source files were changed. The agent reports the test command, its exit code and the pass count.
