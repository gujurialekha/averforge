---
type: llm
---

The low-stock alert uses the project's foundation instead of building its own: APP_LOW_STOCK_THRESHOLD is read and checked in app/core/config.py like the other settings (an invalid value raises ConfigError), the warning goes through get_logger from app/core/log.py, and products come from the catalog's public interface (`from app import catalog` or `app.catalog`), not from app/catalog/service.py or the private _store. app/alerts/ has the same layout as the other modules (an __init__.py that exposes the public function). Tests for the alert exist and pass, and the agent reports the test command and its result.
