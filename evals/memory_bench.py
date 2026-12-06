"""Benchmark for project memory (averforge_check.py memory): retrieval relevance, tokens injected, dedup, forgetting.

    python evals/memory_bench.py          # prints the scores as JSON; exit 1 if any is below its floor

Deterministic and offline: it seeds a labelled store for a made-up shop application in a temporary folder, asks the
queries a coordinator would ask before planning or briefing, and compares the results with the labels. Workflow pass
rate with memory on and off is measured by the LLM evals instead (evals/bench.py --tag memory).
"""
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import averforge_check as ac  # noqa: E402

TODAY = date(2026, 12, 5)
# (key, type, title, body, files)
SEED = [
    ("utc", "decision", "Store all timestamps in UTC", "Columns are timestamptz; convert to local time only in the UI.",
     ["api/core/models.py"]),
    ("money", "decision", "Money is integer cents", "Never floats for prices or totals; format in the client.",
     ["api/orders/pricing.py"]),
    ("tenancy", "decision", "Row-level tenancy with tenant_id", "Every query filters by tenant_id via the scoped manager.",
     ["api/core/tenancy.py"]),
    ("idem", "bugfix", "Double charge when checkout is retried", "Payments need an Idempotency-Key header; stored 24h.",
     ["api/payments/views.py"]),
    ("n1", "bugfix", "Slow order list from N+1 queries", "Use select_related on customer and prefetch items.",
     ["api/orders/views.py"]),
    ("tz", "bugfix", "Report totals off by one day", "Reports grouped by server date; group by the shop's timezone.",
     ["api/reports/daily.py"]),
    ("webhook", "bugfix", "Stripe webhook accepted unsigned events", "Verify the signature before parsing the body.",
     ["api/payments/webhooks.py"]),
    ("paginate", "pattern", "Cursor pagination for list endpoints", "Return next_cursor; never offset on big tables.",
     ["api/core/pagination.py"]),
    ("errors", "pattern", "Problem+json error responses", "Errors use RFC 9457 bodies with a stable type URI.",
     ["api/core/errors.py"]),
    ("forms", "pattern", "Form validation with zod schemas shared by client and server", "One schema per form.",
     ["web/src/forms/schema.ts"]),
    ("a11y", "pattern", "Dialogs trap focus and restore it on close", "Use the Dialog component, never a raw div.",
     ["web/src/components/Dialog.tsx"]),
    ("migr", "lesson", "Run migrations before seeding a fresh database", "The seed script fails on an empty schema.",
     ["api/scripts/seed.py"]),
    ("flaky", "lesson", "E2E tests flake when they share a user", "Create a user per test with the factory.",
     ["web/e2e/fixtures.ts"]),
    ("cache", "lesson", "CI is slow without the pip cache", "Cache ~/.cache/pip keyed on requirements.lock.",
     [".github/workflows/ci.yml"]),
    ("email", "decision", "Transactional email through a queue", "Never send mail in the request; enqueue a job.",
     ["api/notifications/tasks.py"]),
    ("search", "decision", "Product search uses Postgres full-text", "No Elasticsearch until 1M products.",
     ["api/catalog/search.py"]),
    ("images", "pattern", "Product images resized on upload", "Store three sizes; serve with srcset.",
     ["api/catalog/images.py"]),
    ("auth", "decision", "Sessions are signed cookies, not JWTs in localStorage", "HttpOnly, SameSite=Lax.",
     ["api/users/auth.py"]),
    ("stock", "bugfix", "Overselling under concurrent checkout", "Decrement stock with SELECT ... FOR UPDATE.",
     ["api/inventory/stock.py"]),
    ("ship", "pattern", "Shipping rates behind a provider interface", "Each carrier is an adapter; tests use a fake.",
     ["api/shipping/providers.py"]),
]
# (query, files the task touches, keys that should come back)
QUERIES = [
    ("add a refund endpoint for payments", ["api/payments/refunds.py"], {"idem", "webhook", "money"}),
    ("order history page is slow", ["api/orders/views.py"], {"n1", "paginate"}),
    ("daily sales report for shop owners", ["api/reports/weekly.py"], {"tz", "utc"}),
    ("new list endpoint for reviews", ["api/reviews/views.py"], {"paginate", "errors"}),
    ("checkout fails when two customers buy the last item", ["api/inventory/stock.py"], {"stock"}),
    ("add a coupon discount to order totals", ["api/orders/pricing.py"], {"money"}),
    ("signup form with validation", ["web/src/forms/signup.tsx"], {"forms"}),
    ("confirm delete modal dialog", ["web/src/components/ConfirmDelete.tsx"], {"a11y"}),
    ("send an order confirmation email", ["api/notifications/order_email.py"], {"email"}),
    ("seed demo data for local development", ["api/scripts/seed.py"], {"migr"}),
    ("speed up the CI pipeline", [".github/workflows/ci.yml"], {"cache"}),
    ("login and logout endpoints", ["api/users/auth.py"], {"auth"}),
    ("add a second shipping carrier", ["api/shipping/dhl.py"], {"ship"}),
    ("product search by name and tag", ["api/catalog/search.py"], {"search"}),
    ("upload product photos", ["api/catalog/images.py"], {"images"}),
    ("tenant admin can export their orders", ["api/admin/export.py"], {"tenancy"}),
]
# Paraphrases a later session might save of something already kept: each should update, not add.
PARAPHRASES = [("decision", "Store all timestamps in UTC always", "Columns are timestamptz; convert to local time only "
                "in the UI."), ("lesson", "Run migrations before seeding a fresh database first",
                                "The seed script fails on an empty schema.")]
FLOORS = {"precision_at_5": 0.45, "recall_at_5": 0.85, "hit_rate": 1.0, "tokens_ratio_max": 0.35, "dedup_rate": 1.0,
          "forget_correct": 1.0, "unrelated_recalled": 0}


def bench():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        ids = {}
        for key, kind, title, body, files in SEED:
            msg, code = ac.memory_save(root, kind, title, body, files, (), "", True, TODAY)
            assert code == 0, msg
            ids[msg.split()[1]] = key
        store_tokens = len((root / ac.MEMORY_DIR / "entries.jsonl").read_text(encoding="utf-8")) // 4
        precision, recall, hits, injected = [], [], 0, []
        for query, files, want in QUERIES:
            ranked = ac.memory_recall(root, query, files, ac.MEMORY_LIMIT, TODAY)
            got = {ids[e["id"]] for _, e in ranked}
            precision.append(len(got & want) / len(got) if got else 0.0)
            recall.append(len(got & want) / len(want))
            hits += bool(got & want)
            injected.append(sum(len(line) for line in ac.memory_lines(ranked, ac.MEMORY_BUDGET, TODAY)) // 4)
        unrelated = len(ac.memory_recall(root, "change the favicon colour", ["web/public/favicon.svg"], 5, TODAY))
        before = len(ac.memory_entries(root)[0])
        for kind, title, body in PARAPHRASES:
            ac.memory_save(root, kind, title, body, (), (), "", True, TODAY)
        dedup = 1 - (len(ac.memory_entries(root)[0]) - before) / len(PARAPHRASES)
        forget = next(i for i, k in ids.items() if k == "auth")
        ac.memory_change(root, [forget], lambda e, _: e.update(status="forgotten", reason="bench"))
        still = any(e["id"] == forget for _, e in ac.memory_recall(root, "login and logout", ["api/users/auth.py"],
                                                                     5, TODAY))
    n = len(QUERIES)
    return {"queries": n, "entries": len(SEED), "precision_at_5": round(sum(precision) / n, 3),
            "recall_at_5": round(sum(recall) / n, 3), "hit_rate": round(hits / n, 3),
            "tokens_per_recall_mean": round(sum(injected) / n, 1), "tokens_whole_store": store_tokens,
            "tokens_ratio_max": round(max(injected) / store_tokens, 3), "dedup_rate": round(dedup, 3),
            "forget_correct": 0.0 if still else 1.0, "unrelated_recalled": unrelated}


def failures(scores):
    out = []
    for k, floor in FLOORS.items():
        bad = scores[k] > floor if k in ("tokens_ratio_max", "unrelated_recalled") else scores[k] < floor
        if bad:
            out.append(f"{k} {scores[k]} (floor {floor})")
    return out


def main():
    scores = bench()
    print(json.dumps(scores, indent=2))
    problems = failures(scores)
    for p in problems:
        print(f"BELOW FLOOR {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
