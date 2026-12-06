# Case setup: plant over-engineering for `assess code` to find, then commit it so the run starts from a clean tree.
# - api/core/legacy_export.py: nothing imports it (delete list);
# - api/core/text.py pad_left: a hand-written str.rjust, used by reports;
# - api/notifications/channels.py: an abstract base class and a factory with one implementation;
# - api/core/retry.py: a retry helper with options its one caller never sets;
# - web/src/lib/deepClone.ts: a hand-written structuredClone, used by the orders hook.
python3 - <<'PY'
import pathlib, textwrap

def write(path, text):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(text).lstrip())

def patch(path, old, new):
    p = pathlib.Path(path)
    s = p.read_text()
    assert s.count(old) == 1, (path, old)
    p.write_text(s.replace(old, new))

write("api/core/legacy_export.py", '''
    """CSV export of orders, from before reports existed."""
    import csv
    import io


    def export_orders_csv(conn):
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["id", "user_id", "subtotal_cents", "status"])
        for row in conn.execute("SELECT id, user_id, subtotal_cents, status FROM orders"):
            writer.writerow(list(row))
        return out.getvalue()
    ''')

write("api/core/text.py", '''
    def pad_left(value, width, fill=" "):
        """Pad value on the left with fill until it is width characters long."""
        result = str(value)
        while len(result) < width:
            result = fill + result
        return result
    ''')
patch("api/reports/service.py", "from api.core.money import format_cents\n",
      "from api.core.money import format_cents\nfrom api.core.text import pad_left\n")
patch("api/reports/service.py", '"total": format_cents(r["total_cents"])',
      '"total": pad_left(format_cents(r["total_cents"]), 12)')

write("api/notifications/channels.py", '''
    from abc import ABC, abstractmethod

    from api.core.clock import now_iso
    from api.notifications import repository


    class Channel(ABC):
        @abstractmethod
        def send(self, conn, user_id, kind, body):
            ...


    class InAppChannel(Channel):
        def send(self, conn, user_id, kind, body):
            return repository.create(conn, user_id, kind, body, now_iso())


    class ChannelFactory:
        _channels = {"in_app": InAppChannel}

        @classmethod
        def create(cls, kind="in_app"):
            return cls._channels[kind]()
    ''')
patch("api/notifications/service.py", "from api.notifications import repository\n",
      "from api.notifications import repository\nfrom api.notifications.channels import ChannelFactory\n")
patch("api/notifications/service.py", "    return repository.create(conn, user_id, kind, body, now_iso())",
      '    return ChannelFactory.create("in_app").send(conn, user_id, kind, body)')

write("api/core/retry.py", '''
    import random
    import time


    def retry(fn, attempts=3, delay=0.0, backoff=2.0, max_delay=30.0, jitter=False,
              exceptions=(Exception,), on_retry=None):
        """Call fn, retrying on the given exceptions with exponential backoff."""
        wait = delay
        for attempt in range(1, attempts + 1):
            try:
                return fn()
            except exceptions as exc:
                if attempt == attempts:
                    raise
                if on_retry is not None:
                    on_retry(attempt, exc)
                pause = min(wait, max_delay)
                if jitter:
                    pause = random.uniform(0, pause)
                time.sleep(pause)
                wait = wait * backoff
    ''')
patch("api/payments/service.py", "from api.payments import repository\n",
      "from api.core.retry import retry\nfrom api.payments import repository\n")
patch("api/payments/service.py", '    repository.set_status(conn, payment_id, "refunded")',
      '    retry(lambda: repository.set_status(conn, payment_id, "refunded"))')

write("web/src/lib/deepClone.ts", '''
    export function deepClone<T>(value: T): T {
      if (value === null || typeof value !== "object") return value;
      if (value instanceof Date) return new Date(value.getTime()) as T;
      if (Array.isArray(value)) return value.map((v) => deepClone(v)) as T;
      const out: Record<string, unknown> = {};
      for (const [k, v] of Object.entries(value as Record<string, unknown>)) out[k] = deepClone(v);
      return out as T;
    }
    ''')
patch("web/src/features/orders/useOrders.ts", 'import { listOrders } from "./api";\n',
      'import { listOrders } from "./api";\nimport { deepClone } from "../../lib/deepClone";\n')
patch("web/src/features/orders/useOrders.ts", "listOrders().then(setItems)",
      "listOrders().then((data) => setItems(deepClone(data)))")
PY
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "Add export, text, retry and channel helpers"
