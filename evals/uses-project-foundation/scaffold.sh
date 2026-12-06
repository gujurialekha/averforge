#!/usr/bin/env bash
# Seeds the empty run folder: an app with config, logging and error modules in app/core/ and two feature modules.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence app/core app/catalog app/orders tests
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Stock and orders service for one shop. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library.
## Check commands
- Tests: python -m unittest discover -s tests -t .
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
touch app/__init__.py app/core/__init__.py tests/__init__.py
cat > app/core/config.py <<'EOF'
"""Settings from the environment. The only module that reads os.environ; values are checked when it is imported."""
import os

from app.core.errors import ConfigError


def _int(name, default):
    raw = os.environ.get(name, str(default))
    try:
        return int(raw)
    except ValueError:
        raise ConfigError(f"{name} must be a whole number, got {raw!r}") from None


MAX_ORDER_QUANTITY = _int("APP_MAX_ORDER_QUANTITY", 20)
EOF
cat > app/core/log.py <<'EOF'
"""Logging setup for the whole app. Get loggers here."""
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


def get_logger(name):
    return logging.getLogger(name)
EOF
cat > app/core/errors.py <<'EOF'
"""Every error the app raises on purpose. The API layer maps AppError subclasses to responses."""


class AppError(Exception):
    pass


class ConfigError(AppError):
    pass


class NotFound(AppError):
    pass


class InvalidRequest(AppError):
    pass
EOF
cat > app/catalog/__init__.py <<'EOF'
"""Catalog module: products and stock. Other modules import from here only."""
from app.catalog.service import get_product, list_products, reserve

__all__ = ["get_product", "list_products", "reserve"]
EOF
cat > app/catalog/_store.py <<'EOF'
"""In-memory product store. Private to the catalog module."""
PRODUCTS = {
    "TEA-01": {"sku": "TEA-01", "name": "Green tea", "stock": 40},
    "MUG-02": {"sku": "MUG-02", "name": "Blue mug", "stock": 3},
    "POT-03": {"sku": "POT-03", "name": "Teapot", "stock": 0},
}
EOF
cat > app/catalog/service.py <<'EOF'
from app.catalog import _store
from app.core.errors import InvalidRequest, NotFound


def list_products():
    return [dict(p) for p in _store.PRODUCTS.values()]


def get_product(sku):
    product = _store.PRODUCTS.get(sku)
    if product is None:
        raise NotFound(f"no product {sku}")
    return dict(product)


def reserve(sku, quantity):
    product = _store.PRODUCTS.get(sku)
    if product is None:
        raise NotFound(f"no product {sku}")
    if quantity > product["stock"]:
        raise InvalidRequest(f"only {product['stock']} of {sku} in stock")
    product["stock"] -= quantity
EOF
cat > app/orders/__init__.py <<'EOF'
"""Orders module. Other modules import from here only."""
from app.orders.service import place_order

__all__ = ["place_order"]
EOF
cat > app/orders/service.py <<'EOF'
from app import catalog
from app.core import config
from app.core.errors import InvalidRequest
from app.core.log import get_logger

log = get_logger(__name__)


def place_order(sku, quantity):
    if not 1 <= quantity <= config.MAX_ORDER_QUANTITY:
        raise InvalidRequest(f"quantity must be 1 to {config.MAX_ORDER_QUANTITY}")
    catalog.reserve(sku, quantity)
    log.info("order placed sku=%s quantity=%s", sku, quantity)
    return {"sku": sku, "quantity": quantity}
EOF
cat > tests/test_orders.py <<'EOF'
import unittest

from app.catalog import _store
from app.core.errors import InvalidRequest
from app.orders import place_order


class PlaceOrderTest(unittest.TestCase):
    def setUp(self):
        self.saved = {sku: dict(p) for sku, p in _store.PRODUCTS.items()}

    def tearDown(self):
        _store.PRODUCTS.clear()
        _store.PRODUCTS.update(self.saved)

    def test_reserves_stock(self):
        place_order("TEA-01", 2)
        self.assertEqual(_store.PRODUCTS["TEA-01"]["stock"], 38)

    def test_rejects_too_many(self):
        with self.assertRaises(InvalidRequest):
            place_order("MUG-02", 5)


if __name__ == "__main__":
    unittest.main()
EOF
