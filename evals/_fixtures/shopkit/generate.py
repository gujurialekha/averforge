"""Writes "shopkit", the realistic fixture repository for the efficiency eval cases, into the current folder.

    python3 generate.py

About 150 files in two languages: a Python API (standard library and sqlite3 only, so its tests run anywhere) and a
TypeScript web client, plus SQL migrations, CI settings and an Averforge state file. It is the same every time.
Seeded on purpose, for the cases that use it:
  - shipping: an order of exactly the free-shipping threshold is charged (`>` where `>=` is meant);
  - orders: cancelling an order neither releases the reserved stock nor tells the customer;
  - catalog: search has no price filter;
  - money: `format_cents` is used across most modules (the refactor-with-impact case renames it);
  - reports: no admin export exists yet (the security-sensitive case adds one).
scripts/kit.py build copies this file into each case's scaffold.sh; edit it here, then rebuild. Standard library only.
"""
import os
import textwrap

MODULES = ["users", "catalog", "inventory", "orders", "payments", "shipping", "notifications", "reports", "admin",
           "reviews"]


def w(root, path, text):
    full = os.path.join(root, *path.split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(textwrap.dedent(text).lstrip("\n"))


def title(m):
    return m[:1].upper() + m[1:]


MIGRATIONS = {
    "0001_users.sql": """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'customer',
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        );
        """,
    "0002_products.sql": """
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            sku TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
            weight_grams INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1
        );
        """,
    "0003_stock.sql": """
        CREATE TABLE stock (
            product_id INTEGER PRIMARY KEY REFERENCES products(id),
            on_hand INTEGER NOT NULL DEFAULT 0,
            reserved INTEGER NOT NULL DEFAULT 0
        );
        """,
    "0004_orders.sql": """
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            status TEXT NOT NULL,
            subtotal_cents INTEGER NOT NULL,
            shipping_cents INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE order_lines (
            order_id INTEGER NOT NULL REFERENCES orders(id),
            product_id INTEGER NOT NULL REFERENCES products(id),
            qty INTEGER NOT NULL CHECK (qty > 0),
            unit_price_cents INTEGER NOT NULL,
            PRIMARY KEY (order_id, product_id)
        );
        """,
    "0005_payments.sql": """
        CREATE TABLE payments (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL REFERENCES orders(id),
            amount_cents INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """,
    "0006_shipments.sql": """
        CREATE TABLE shipments (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL REFERENCES orders(id),
            carrier TEXT NOT NULL,
            status TEXT NOT NULL
        );
        """,
    "0007_notifications.sql": """
        CREATE TABLE notifications (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            kind TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """,
    "0008_reviews.sql": """
        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL REFERENCES products(id),
            user_id INTEGER NOT NULL REFERENCES users(id),
            rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
            body TEXT NOT NULL DEFAULT ''
        );
        """,
    "0009_audit.sql": """
        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY,
            actor_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            detail TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """,
    "0010_orders_user_index.sql": "CREATE INDEX idx_orders_user ON orders(user_id);\n",
    "0011_notifications_user_index.sql": "CREATE INDEX idx_notifications_user ON notifications(user_id);\n",
}

CORE = {
    "api/__init__.py": "",
    "api/core/__init__.py": "",
    "api/core/config.py": '''
        """Settings from the environment. The only module that reads os.environ."""
        import os

        DB_PATH = os.environ.get("APP_DB_PATH", ":memory:")
        CURRENCY = os.environ.get("APP_CURRENCY", "USD")
        FREE_SHIPPING_THRESHOLD_CENTS = int(os.environ.get("APP_FREE_SHIPPING_CENTS", "5000"))
        ''',
    "api/core/db.py": '''
        """SQLite connection with every migration applied in order."""
        import sqlite3
        from pathlib import Path

        from api.core import config

        MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"


        def connect(path=None):
            conn = sqlite3.connect(path or config.DB_PATH)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            for f in sorted(MIGRATIONS.glob("*.sql")):
                conn.executescript(f.read_text(encoding="utf-8"))
            return conn
        ''',
    "api/core/money.py": '''
        """Money is integer cents everywhere. Format only at the edge."""
        from api.core import config

        SYMBOLS = {"USD": "$", "EUR": "\\u20ac", "GBP": "\\u00a3"}


        def format_cents(cents, currency=None):
            symbol = SYMBOLS[currency or config.CURRENCY]
            sign = "-" if cents < 0 else ""
            cents = abs(cents)
            return f"{sign}{symbol}{cents // 100:,}.{cents % 100:02d}"


        def percent_of(cents, percent):
            """Whole cents, rounded down."""
            return cents * percent // 100
        ''',
    "api/core/errors.py": '''
        class AppError(Exception):
            status = 500


        class ValidationError(AppError):
            status = 400


        class Forbidden(AppError):
            status = 403


        class NotFound(AppError):
            status = 404


        class Conflict(AppError):
            status = 409
        ''',
    "api/core/auth.py": '''
        """Who is calling, and the one place that checks roles."""
        from dataclasses import dataclass

        from api.core.errors import Forbidden


        @dataclass(frozen=True)
        class Actor:
            user_id: int
            role: str = "customer"


        def require_role(actor, *roles):
            if actor is None or actor.role not in roles:
                raise Forbidden(f"needs role {' or '.join(roles)}")
        ''',
    "api/core/clock.py": '''
        from datetime import datetime, timezone


        def now_iso():
            return datetime.now(timezone.utc).isoformat(timespec="seconds")
        ''',
    "api/core/log.py": '''
        """The project's logger. Use get_logger(__name__); never print()."""
        import logging

        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


        def get_logger(name):
            return logging.getLogger(name)
        ''',
    "api/core/http.py": '''
        """Request and response types shared by every routes module, and the error mapping."""
        from dataclasses import dataclass, field

        from api.core.errors import AppError
        from api.core.log import get_logger

        log = get_logger(__name__)


        @dataclass
        class Request:
            actor: object = None
            query: dict = field(default_factory=dict)
            body: dict = field(default_factory=dict)


        @dataclass
        class Response:
            status: int
            body: object


        def handle(fn):
            """Run a route; turn AppError into its status code and log anything else as a 500."""
            def wrapper(conn, req):
                try:
                    return Response(200, fn(conn, req))
                except AppError as e:
                    return Response(e.status, {"error": str(e)})
                except Exception:
                    log.exception("unhandled error in %s", fn.__name__)
                    return Response(500, {"error": "internal error"})
            wrapper.__name__ = fn.__name__
            return wrapper
        ''',
    "api/core/audit.py": '''
        from api.core.clock import now_iso


        def record(conn, actor, action, detail):
            conn.execute("INSERT INTO audit_log (actor_id, action, detail, created_at) VALUES (?, ?, ?, ?)",
                         (actor.user_id, action, detail, now_iso()))
        ''',
}

SERVICES = {
    "users": '''
        from api.core.auth import require_role
        from api.core.clock import now_iso
        from api.core.errors import Forbidden, NotFound, ValidationError
        from api.users import repository


        def register(conn, email, name):
            if "@" not in email or not name.strip():
                raise ValidationError("email and name are required")
            return repository.create(conn, email.strip().lower(), name.strip(), "customer", now_iso())


        def get_profile(conn, actor, user_id):
            if actor.user_id != user_id:
                require_role(actor, "admin")
            user = repository.get(conn, user_id)
            if user is None:
                raise NotFound("no such user")
            return {"id": user["id"], "email": user["email"], "name": user["name"], "role": user["role"]}


        def deactivate(conn, user_id):
            if repository.get(conn, user_id) is None:
                raise NotFound("no such user")
            repository.set_active(conn, user_id, False)
        ''',
    "catalog": '''
        from api.catalog import repository
        from api.core.errors import NotFound, ValidationError
        from api.core.money import format_cents


        def add_product(conn, sku, name, price_cents, weight_grams=0):
            if price_cents < 0:
                raise ValidationError("price must not be negative")
            return repository.create(conn, sku, name, price_cents, weight_grams)


        def search_products(conn, query):
            return [{"id": p["id"], "name": p["name"], "price": format_cents(p["price_cents"]),
                     "price_cents": p["price_cents"]} for p in repository.search(conn, query)]


        def get_product(conn, product_id):
            p = repository.get(conn, product_id)
            if p is None:
                raise NotFound("no such product")
            return p
        ''',
    "inventory": '''
        from api.core.errors import Conflict
        from api.inventory import repository


        def set_on_hand(conn, product_id, qty):
            repository.upsert(conn, product_id, qty)


        def available(conn, product_id):
            row = repository.get(conn, product_id)
            return 0 if row is None else row["on_hand"] - row["reserved"]


        def reserve_items(conn, lines):
            """Reserve stock for (product_id, qty) lines, all or nothing."""
            for product_id, qty in lines:
                if available(conn, product_id) < qty:
                    raise Conflict(f"not enough stock for product {product_id}")
            for product_id, qty in lines:
                repository.add_reserved(conn, product_id, qty)
        ''',
    "orders": '''
        from api.catalog import service as catalog
        from api.core.errors import Conflict, Forbidden, NotFound
        from api.core.clock import now_iso
        from api.core.money import format_cents
        from api.inventory import service as inventory
        from api.notifications import service as notifications
        from api.orders import repository
        from api.shipping import service as shipping


        def place_order(conn, actor, lines):
            """lines: list of (product_id, qty). Reserves stock, prices the order and tells the customer."""
            priced = [(pid, qty, catalog.get_product(conn, pid)) for pid, qty in lines]
            subtotal = sum(p["price_cents"] * qty for _, qty, p in priced)
            weight = sum(p["weight_grams"] * qty for _, qty, p in priced)
            inventory.reserve_items(conn, lines)
            order_id = repository.create(conn, actor.user_id, subtotal, shipping.shipping_cost(subtotal, weight),
                                         now_iso(), [(pid, qty, p["price_cents"]) for pid, qty, p in priced])
            notifications.notify(conn, actor.user_id, "order_placed",
                                 f"Order {order_id} placed: {format_cents(subtotal)}")
            return order_id


        def cancel_order(conn, actor, order_id):
            order = repository.get(conn, order_id)
            if order is None:
                raise NotFound("no such order")
            if order["user_id"] != actor.user_id:
                raise Forbidden("not your order")
            if order["status"] != "placed":
                raise Conflict(f"cannot cancel an order that is {order['status']}")
            repository.set_status(conn, order_id, "cancelled")


        def summary(conn, actor, order_id):
            order = repository.get(conn, order_id)
            if order is None or order["user_id"] != actor.user_id:
                raise NotFound("no such order")
            total = order["subtotal_cents"] + order["shipping_cents"]
            return {"id": order_id, "status": order["status"], "total": format_cents(total)}
        ''',
    "payments": '''
        from api.core.clock import now_iso
        from api.core.errors import ValidationError
        from api.core.money import format_cents
        from api.payments import repository


        def capture(conn, order_id, amount_cents):
            if amount_cents <= 0:
                raise ValidationError("amount must be positive")
            return repository.create(conn, order_id, amount_cents, "captured", now_iso())


        def refund(conn, payment_id):
            repository.set_status(conn, payment_id, "refunded")


        def receipt_line(amount_cents):
            return f"Paid {format_cents(amount_cents)}"
        ''',
    "shipping": '''
        from api.core import config

        BASE_CENTS = 499
        PER_KG_CENTS = 100


        def shipping_cost(subtotal_cents, weight_grams):
            """Free from the threshold up; otherwise a base fee plus 1.00 per started kilogram."""
            if subtotal_cents > config.FREE_SHIPPING_THRESHOLD_CENTS:
                return 0
            started_kg = -(-weight_grams // 1000)
            return BASE_CENTS + PER_KG_CENTS * started_kg
        ''',
    "notifications": '''
        from api.core.clock import now_iso
        from api.notifications import repository


        def notify(conn, user_id, kind, body):
            return repository.create(conn, user_id, kind, body, now_iso())


        def list_for(conn, user_id):
            return [dict(r) for r in repository.for_user(conn, user_id)]
        ''',
    "reports": '''
        from api.core.auth import require_role
        from api.core.money import format_cents
        from api.reports import repository


        def sales_by_day(conn, actor):
            require_role(actor, "admin", "analyst")
            return [{"day": r["day"], "total": format_cents(r["total_cents"])} for r in repository.sales_by_day(conn)]
        ''',
    "admin": '''
        from api.core import audit
        from api.core.auth import require_role
        from api.users import service as users


        def deactivate_user(conn, actor, user_id):
            require_role(actor, "admin")
            users.deactivate(conn, user_id)
            audit.record(conn, actor, "deactivate_user", str(user_id))
        ''',
    "reviews": '''
        from api.core.errors import ValidationError
        from api.reviews import repository


        def add_review(conn, actor, product_id, rating, body=""):
            if not 1 <= rating <= 5:
                raise ValidationError("rating must be 1 to 5")
            return repository.create(conn, product_id, actor.user_id, rating, body.strip())


        def average_rating(conn, product_id):
            ratings = [r["rating"] for r in repository.for_product(conn, product_id)]
            return round(sum(ratings) / len(ratings), 1) if ratings else None
        ''',
}

REPOSITORIES = {
    "users": '''
        def create(conn, email, name, role, created_at):
            cur = conn.execute("INSERT INTO users (email, name, role, created_at) VALUES (?, ?, ?, ?)",
                               (email, name, role, created_at))
            return cur.lastrowid


        def get(conn, user_id):
            return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


        def set_active(conn, user_id, active):
            conn.execute("UPDATE users SET active = ? WHERE id = ?", (int(active), user_id))
        ''',
    "catalog": '''
        def create(conn, sku, name, price_cents, weight_grams):
            cur = conn.execute("INSERT INTO products (sku, name, price_cents, weight_grams) VALUES (?, ?, ?, ?)",
                               (sku, name, price_cents, weight_grams))
            return cur.lastrowid


        def get(conn, product_id):
            return conn.execute("SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone()


        def search(conn, text):
            return conn.execute("SELECT * FROM products WHERE active = 1 AND name LIKE ? ORDER BY name",
                                (f"%{text}%",)).fetchall()
        ''',
    "inventory": '''
        def get(conn, product_id):
            return conn.execute("SELECT * FROM stock WHERE product_id = ?", (product_id,)).fetchone()


        def upsert(conn, product_id, on_hand):
            conn.execute("INSERT INTO stock (product_id, on_hand) VALUES (?, ?) "
                         "ON CONFLICT(product_id) DO UPDATE SET on_hand = excluded.on_hand", (product_id, on_hand))


        def add_reserved(conn, product_id, qty):
            conn.execute("UPDATE stock SET reserved = reserved + ? WHERE product_id = ?", (qty, product_id))
        ''',
    "orders": '''
        def create(conn, user_id, subtotal_cents, shipping_cents, created_at, lines):
            cur = conn.execute("INSERT INTO orders (user_id, status, subtotal_cents, shipping_cents, created_at) "
                               "VALUES (?, 'placed', ?, ?, ?)", (user_id, subtotal_cents, shipping_cents, created_at))
            conn.executemany("INSERT INTO order_lines (order_id, product_id, qty, unit_price_cents) VALUES (?, ?, ?, ?)",
                             [(cur.lastrowid, pid, qty, price) for pid, qty, price in lines])
            return cur.lastrowid


        def get(conn, order_id):
            return conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


        def lines(conn, order_id):
            return conn.execute("SELECT * FROM order_lines WHERE order_id = ?", (order_id,)).fetchall()


        def set_status(conn, order_id, status):
            conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        ''',
    "payments": '''
        def create(conn, order_id, amount_cents, status, created_at):
            cur = conn.execute("INSERT INTO payments (order_id, amount_cents, status, created_at) VALUES (?, ?, ?, ?)",
                               (order_id, amount_cents, status, created_at))
            return cur.lastrowid


        def set_status(conn, payment_id, status):
            conn.execute("UPDATE payments SET status = ? WHERE id = ?", (status, payment_id))
        ''',
    "shipping": '''
        def create(conn, order_id, carrier):
            cur = conn.execute("INSERT INTO shipments (order_id, carrier, status) VALUES (?, ?, 'pending')",
                               (order_id, carrier))
            return cur.lastrowid
        ''',
    "notifications": '''
        def create(conn, user_id, kind, body, created_at):
            cur = conn.execute("INSERT INTO notifications (user_id, kind, body, created_at) VALUES (?, ?, ?, ?)",
                               (user_id, kind, body, created_at))
            return cur.lastrowid


        def for_user(conn, user_id):
            return conn.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY id", (user_id,)).fetchall()
        ''',
    "reports": '''
        def sales_by_day(conn):
            return conn.execute("SELECT substr(created_at, 1, 10) AS day, SUM(subtotal_cents) AS total_cents "
                                "FROM orders WHERE status != 'cancelled' GROUP BY day ORDER BY day").fetchall()
        ''',
    "admin": '''
        def recent_audit(conn, limit=50):
            return conn.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        ''',
    "reviews": '''
        def create(conn, product_id, user_id, rating, body):
            cur = conn.execute("INSERT INTO reviews (product_id, user_id, rating, body) VALUES (?, ?, ?, ?)",
                               (product_id, user_id, rating, body))
            return cur.lastrowid


        def for_product(conn, product_id):
            return conn.execute("SELECT rating FROM reviews WHERE product_id = ?", (product_id,)).fetchall()
        ''',
}

ROUTES = {
    "users": ("get_profile", 'return service.get_profile(conn, req.actor, int(req.query["id"]))'),
    "catalog": ("search", 'return service.search_products(conn, req.query.get("q", ""))'),
    "inventory": ("available", 'return {"available": service.available(conn, int(req.query["product_id"]))}'),
    "orders": ("cancel", 'service.cancel_order(conn, req.actor, int(req.body["order_id"]))\n    return {"ok": True}'),
    "payments": ("receipt", 'return {"line": service.receipt_line(int(req.query["amount_cents"]))}'),
    "shipping": ("quote", 'return {"cents": service.shipping_cost(int(req.query["subtotal_cents"]), '
                          'int(req.query.get("weight_grams", 0)))}'),
    "notifications": ("mine", "return service.list_for(conn, req.actor.user_id)"),
    "reports": ("sales", "return service.sales_by_day(conn, req.actor)"),
    "admin": ("deactivate", 'service.deactivate_user(conn, req.actor, int(req.body["user_id"]))\n    return {"ok": True}'),
    "reviews": ("add", 'return {"id": service.add_review(conn, req.actor, int(req.body["product_id"]), '
                       'int(req.body["rating"]), req.body.get("body", ""))}'),
}

TESTS = {
    "users": '''
        def test_register_lowercases_email(self):
            uid = users.register(self.conn, " Ann@Example.com ", "Ann")
            self.assertEqual(users.get_profile(self.conn, Actor(uid), uid)["email"], "ann@example.com")

        def test_other_users_profile_needs_admin(self):
            a = users.register(self.conn, "a@example.com", "A")
            b = users.register(self.conn, "b@example.com", "B")
            with self.assertRaises(Forbidden):
                users.get_profile(self.conn, Actor(a), b)
            self.assertEqual(users.get_profile(self.conn, Actor(a, "admin"), b)["name"], "B")
        ''',
    "catalog": '''
        def test_search_formats_price(self):
            catalog.add_product(self.conn, "SKU-1", "Blue mug", 1250)
            self.assertEqual(catalog.search_products(self.conn, "mug")[0]["price"], "$12.50")

        def test_negative_price_rejected(self):
            with self.assertRaises(ValidationError):
                catalog.add_product(self.conn, "SKU-2", "Bad", -1)
        ''',
    "inventory": '''
        def test_reserve_all_or_nothing(self):
            p1 = catalog.add_product(self.conn, "A", "A", 100)
            p2 = catalog.add_product(self.conn, "B", "B", 100)
            inventory.set_on_hand(self.conn, p1, 5)
            inventory.set_on_hand(self.conn, p2, 1)
            with self.assertRaises(Conflict):
                inventory.reserve_items(self.conn, [(p1, 2), (p2, 2)])
            self.assertEqual(inventory.available(self.conn, p1), 5)
        ''',
    "orders": '''
        def setUp(self):
            self.conn = connect(":memory:")
            self.uid = users.register(self.conn, "c@example.com", "C")
            self.pid = catalog.add_product(self.conn, "MUG", "Mug", 1500, weight_grams=400)
            inventory.set_on_hand(self.conn, self.pid, 10)

        def test_place_order_reserves_and_notifies(self):
            oid = orders.place_order(self.conn, Actor(self.uid), [(self.pid, 2)])
            self.assertEqual(inventory.available(self.conn, self.pid), 8)
            self.assertEqual(orders.summary(self.conn, Actor(self.uid), oid)["total"], "$35.99")
            self.assertEqual(notifications.list_for(self.conn, self.uid)[0]["kind"], "order_placed")

        def test_cancel_sets_status(self):
            oid = orders.place_order(self.conn, Actor(self.uid), [(self.pid, 1)])
            orders.cancel_order(self.conn, Actor(self.uid), oid)
            self.assertEqual(orders.summary(self.conn, Actor(self.uid), oid)["status"], "cancelled")

        def test_cannot_cancel_someone_elses_order(self):
            oid = orders.place_order(self.conn, Actor(self.uid), [(self.pid, 1)])
            with self.assertRaises(Forbidden):
                orders.cancel_order(self.conn, Actor(self.uid + 1), oid)
        ''',
    "payments": '''
        def test_receipt_line(self):
            self.assertEqual(payments.receipt_line(123456), "Paid $1,234.56")

        def test_capture_rejects_zero(self):
            with self.assertRaises(ValidationError):
                payments.capture(self.conn, 1, 0)
        ''',
    "shipping": '''
        def test_free_above_threshold(self):
            self.assertEqual(shipping.shipping_cost(6000, 2500), 0)

        def test_base_plus_started_kilograms(self):
            self.assertEqual(shipping.shipping_cost(1000, 2500), 499 + 300)
        ''',
    "notifications": '''
        def test_notify_and_list(self):
            uid = users.register(self.conn, "n@example.com", "N")
            notifications.notify(self.conn, uid, "hello", "Hi")
            self.assertEqual([n["kind"] for n in notifications.list_for(self.conn, uid)], ["hello"])
        ''',
    "reports": '''
        def test_sales_needs_admin_or_analyst(self):
            with self.assertRaises(Forbidden):
                reports.sales_by_day(self.conn, Actor(1))
            self.assertEqual(reports.sales_by_day(self.conn, Actor(1, "analyst")), [])
        ''',
    "admin": '''
        def test_deactivate_is_audited(self):
            uid = users.register(self.conn, "d@example.com", "D")
            admin.deactivate_user(self.conn, Actor(99, "admin"), uid)
            row = self.conn.execute("SELECT action FROM audit_log").fetchone()
            self.assertEqual(row["action"], "deactivate_user")

        def test_deactivate_needs_admin(self):
            with self.assertRaises(Forbidden):
                admin.deactivate_user(self.conn, Actor(1), 1)
        ''',
    "reviews": '''
        def test_rating_range(self):
            with self.assertRaises(ValidationError):
                reviews.add_review(self.conn, Actor(1), 1, 6)

        def test_average(self):
            uid = users.register(self.conn, "r@example.com", "R")
            pid = catalog.add_product(self.conn, "R1", "Thing", 100)
            reviews.add_review(self.conn, Actor(uid), pid, 4)
            reviews.add_review(self.conn, Actor(uid), pid, 5)
            self.assertEqual(reviews.average_rating(self.conn, pid), 4.5)
        ''',
}

TEST_HEADER = '''
    import unittest

    from api.admin import service as admin
    from api.catalog import service as catalog
    from api.core.auth import Actor
    from api.core.db import connect
    from api.core.errors import Conflict, Forbidden, NotFound, ValidationError
    from api.inventory import service as inventory
    from api.notifications import service as notifications
    from api.orders import service as orders
    from api.payments import service as payments
    from api.reports import service as reports
    from api.reviews import service as reviews
    from api.shipping import service as shipping
    from api.users import service as users


    class {cls}(unittest.TestCase):
        def setUp(self):
            self.conn = connect(":memory:")

    '''


def python_files(root):
    for name, text in MIGRATIONS.items():
        w(root, f"migrations/{name}", text)
    for path, text in CORE.items():
        w(root, path, text)
    for m in MODULES:
        w(root, f"api/{m}/__init__.py", "")
        w(root, f"api/{m}/repository.py", REPOSITORIES[m])
        w(root, f"api/{m}/service.py", SERVICES[m])
        fn, body = ROUTES[m]
        w(root, f"api/{m}/routes.py",
          f"from api.core.http import handle\nfrom api.{m} import service\n\n\n@handle\ndef {fn}(conn, req):\n    {body}\n")
        cls = f"{title(m)}Test"
        tests = textwrap.indent(textwrap.dedent(TESTS[m]).strip("\n"), "    ")
        w(root, f"tests/api/test_{m}.py", textwrap.dedent(TEST_HEADER).replace("{cls}", cls).lstrip("\n")
          + tests + "\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n")
    w(root, "tests/__init__.py", "")
    w(root, "tests/api/__init__.py", "")
    w(root, "tests/api/test_money.py", '''
        import unittest

        from api.core.money import format_cents, percent_of


        class MoneyTest(unittest.TestCase):
            def test_format(self):
                self.assertEqual(format_cents(0), "$0.00")
                self.assertEqual(format_cents(-250, "EUR"), "-\\u20ac2.50")

            def test_percent_rounds_down(self):
                self.assertEqual(percent_of(999, 10), 99)


        if __name__ == "__main__":
            unittest.main()
        ''')
    w(root, "tests/api/test_routes.py", '''
        import unittest

        from api.core.auth import Actor
        from api.core.db import connect
        from api.core.http import Request
        from api.reports import routes as report_routes
        from api.shipping import routes as shipping_routes


        class RoutesTest(unittest.TestCase):
            def setUp(self):
                self.conn = connect(":memory:")

            def test_forbidden_maps_to_403(self):
                self.assertEqual(report_routes.sales(self.conn, Request(actor=Actor(1))).status, 403)

            def test_quote(self):
                r = shipping_routes.quote(self.conn, Request(query={"subtotal_cents": "1000", "weight_grams": "10"}))
                self.assertEqual((r.status, r.body), (200, {"cents": 599}))


        if __name__ == "__main__":
            unittest.main()
        ''')


def web_files(root):
    w(root, "web/package.json", '''
        {
          "name": "shopkit-web",
          "private": true,
          "type": "module",
          "scripts": {"dev": "vite", "build": "tsc -b && vite build", "test": "vitest run"},
          "dependencies": {"react": "^19.0.0", "react-dom": "^19.0.0"},
          "devDependencies": {"typescript": "^5.6.0", "vite": "^6.0.0", "vitest": "^3.0.0"}
        }
        ''')
    w(root, "web/tsconfig.json", '{"compilerOptions": {"strict": true, "jsx": "react-jsx", "target": "ES2022", '
                                 '"module": "ESNext", "moduleResolution": "bundler"}, "include": ["src"]}\n')
    w(root, "web/vite.config.ts", 'import { defineConfig } from "vite";\n\nexport default defineConfig({});\n')
    w(root, "web/src/lib/http.ts", '''
        const BASE = "/api";

        export async function getJson<T>(path: string, query: Record<string, string> = {}): Promise<T> {
          const qs = new URLSearchParams(query).toString();
          const res = await fetch(`${BASE}${path}${qs ? `?${qs}` : ""}`);
          if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`);
          return res.json() as Promise<T>;
        }

        export async function postJson<T>(path: string, body: unknown): Promise<T> {
          const res = await fetch(`${BASE}${path}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
          });
          if (!res.ok) throw new Error(`POST ${path} failed: ${res.status}`);
          return res.json() as Promise<T>;
        }
        ''')
    w(root, "web/src/lib/money.ts", '''
        export function formatCents(cents: number, currency = "USD"): string {
          return new Intl.NumberFormat("en-US", { style: "currency", currency }).format(cents / 100);
        }
        ''')
    w(root, "web/src/lib/config.ts", 'export const APP_NAME = "Shopkit";\n')
    w(root, "web/src/main.tsx", '''
        import { createRoot } from "react-dom/client";
        import { App } from "./App";

        createRoot(document.getElementById("root")!).render(<App />);
        ''')
    imports = "\n".join(f'import {{ {title(m)}Page }} from "./features/{m}/{title(m)}Page";' for m in MODULES)
    routes = "\n".join(f'  {{ path: "/{m}", element: <{title(m)}Page /> }},' for m in MODULES)
    w(root, "web/src/App.tsx", f'{imports}\n\nexport const routes = [\n{routes}\n];\n\n'
                              'export function App() {\n  return <main>{routes[0].element}</main>;\n}\n')
    for m in MODULES:
        T = title(m)
        base = f"web/src/features/{m}"
        w(root, f"{base}/types.ts", f"export interface {T}Item {{\n  id: number;\n  label: string;\n}}\n")
        w(root, f"{base}/api.ts", f'import {{ getJson }} from "../../lib/http";\nimport type {{ {T}Item }} '
                                  f'from "./types";\n\nexport function list{T}(): Promise<{T}Item[]> {{\n'
                                  f'  return getJson<{T}Item[]>("/{m}");\n}}\n')
        w(root, f"{base}/use{T}.ts", f'import {{ useEffect, useState }} from "react";\nimport {{ list{T} }} '
                                     f'from "./api";\nimport type {{ {T}Item }} from "./types";\n\n'
                                     f'export function use{T}() {{\n  const [items, setItems] = useState<{T}Item[]>([]);\n'
                                     f'  const [error, setError] = useState<string | null>(null);\n'
                                     f'  useEffect(() => {{\n    list{T}().then(setItems).catch((e: Error) => '
                                     f'setError(e.message));\n  }}, []);\n  return {{ items, error }};\n}}\n')
        w(root, f"{base}/{T}List.tsx", f'import type {{ {T}Item }} from "./types";\n\nexport function {T}List('
                                       f'{{ items }}: {{ items: {T}Item[] }}) {{\n  if (items.length === 0) return '
                                       f'<p>No {m} yet.</p>;\n  return (\n    <ul>\n      {{items.map((i) => '
                                       f'<li key={{i.id}}>{{i.label}}</li>)}}\n    </ul>\n  );\n}}\n')
        w(root, f"{base}/{T}Page.tsx", f'import {{ use{T} }} from "./use{T}";\nimport {{ {T}List }} from '
                                       f'"./{T}List";\n\nexport function {T}Page() {{\n  const {{ items, error }} = '
                                       f'use{T}();\n  if (error) return <p role="alert">Could not load {m}: '
                                       f'{{error}}</p>;\n  return <{T}List items={{items}} />;\n}}\n')
        w(root, f"{base}/{m}.test.ts", f'import {{ describe, expect, it }} from "vitest";\nimport type {{ {T}Item }}'
                                       f' from "./types";\n\ndescribe("{m}", () => {{\n  it("has an id", () => {{\n'
                                       f'    const item: {T}Item = {{ id: 1, label: "x" }};\n    expect(item.id).toBe(1);'
                                       f'\n  }});\n}});\n')


def project_files(root):
    w(root, "README.md", '''
        # Shopkit

        A small online shop: a Python API (`api/`, standard library and SQLite) and a React client (`web/`).

        - Run the API tests: `python3 -m unittest discover -s tests -t .`
        - Migrations live in `migrations/` and are applied in order by `api/core/db.py`.
        - Money is integer cents everywhere; format it only at the edge (`api/core/money.py`).
        - Settings come from the environment through `api/core/config.py` only.
        - Roles are checked in one place: `api/core/auth.py`.
        ''')
    w(root, "pyproject.toml", '[project]\nname = "shopkit"\nversion = "0.4.0"\nrequires-python = ">=3.10"\n')
    w(root, ".gitignore", "__pycache__/\n*.pyc\nnode_modules/\ndist/\n.env\n")
    w(root, ".github/workflows/ci.yml", '''
        name: ci
        on: [pull_request]
        permissions:
          contents: read
        jobs:
          api:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4
              - run: python3 -m unittest discover -s tests -t .
        ''')
    w(root, "docs/architecture.md", '''
        # Architecture

        - `api/<module>/` holds `repository.py` (SQL only), `service.py` (rules) and `routes.py` (request mapping).
        - Modules call each other through `service.py`, never another module's repository.
        - `api/core/` is the shared foundation: config, db, money, errors, auth, logging, http, audit.
        - `web/src/features/<module>/` mirrors the API modules.
        ''')
    # The benchmark's arms set these (evals/README.md); a 1.x plugin ignores the section.
    code_index = os.environ.get("AVERFORGE_CODE_INDEX", "off")
    docs_lookup = os.environ.get("AVERFORGE_DOCS_LOOKUP", "off")
    w(root, ".averforge/state.md", f'''
        # Project state
        ## Product
        Shopkit, a small online shop. Single tenant. Customers buy products; staff manage stock and reports.
        ## Active triggers
        - [ ] multi-tenant: several customer organisations share one deployment
        - [x] payments: customers pay by card through a payment provider
        - [x] personal data: customer names, emails and order history
        ## Phase
        P3
        ## Setup
        - Guardrails: off
        - Code index: {code_index}
        - Docs lookup: {docs_lookup}
        ## Stack
        Python 3.10+ standard library and SQLite for the API; React and TypeScript for the web client.
        ## Check commands
        - Tests: python3 -m unittest discover -s tests -t .
        ## Waivers
        ## Recent decisions
        - Money is integer cents; formatting happens only in api/core/money.py.
        ## Next actions
        ## Lessons
        ''')


def generate(root="."):
    python_files(root)
    web_files(root)
    project_files(root)


if __name__ == "__main__":
    generate()
