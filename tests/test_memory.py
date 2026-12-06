"""Tests for project memory (averforge_check.py memory ...): save, recall under a budget, dedup, forget, supersede,
decay and prune, secret refusal, hand-edit safety, and the SessionStart pointer in hooks/handoff.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "hooks"))
import averforge_check as ac  # noqa: E402
import handoff  # noqa: E402

TODAY = date(2026, 12, 5)


def run(*args):
    return subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "averforge_check.py"), "memory", *args],
                          capture_output=True, text=True, encoding="utf-8")


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def save(self, kind, title, body="", files=(), verified=False, today=TODAY):
        msg, code = ac.memory_save(self.root, kind, title, body, files, (), "", verified, today)
        self.assertEqual(code, 0, msg)
        return msg.split()[1]

    def entries(self):
        return {e["id"]: e for e in ac.memory_entries(self.root)[0]}

    def test_round_trip_and_recall_ranks_the_relevant_entry_first(self):
        utc = self.save("decision", "Store timestamps in UTC", "Convert at the edge", ["src/db/models.py"], True)
        pay = self.save("bugfix", "Checkout double charge on retry", "Idempotency key on POST /payments",
                        ["src/payments/api.py"])
        ranked = ac.memory_recall(self.root, "retry a failed payment", ["src/payments/refund.py"], today=TODAY)
        self.assertEqual([e["id"] for _, e in ranked], [pay])
        ranked = ac.memory_recall(self.root, "timestamp timezone", today=TODAY)
        self.assertEqual([e["id"] for _, e in ranked], [utc])
        self.assertEqual(self.entries()[utc]["confidence"], 0.8)  # verified by the evidence gate
        self.assertEqual(self.entries()[pay]["confidence"], 0.5)

    def test_unrelated_query_recalls_nothing(self):
        self.save("decision", "Store timestamps in UTC", "Convert at the edge", ["src/db/models.py"])
        self.assertEqual(ac.memory_recall(self.root, "button colour on the landing page", ["web/app.css"],
                                          today=TODAY), [])

    def test_file_paths_match_by_path_not_by_their_words(self):
        self.save("decision", "Store timestamps in UTC", "", ["src/db/models.py"])
        self.assertEqual(ac.memory_recall(self.root, "", ["src/payments/api.py"], today=TODAY), [])
        self.assertEqual(len(ac.memory_recall(self.root, "", ["src/db/models.py"], today=TODAY)), 1)
        self.assertEqual(len(ac.memory_recall(self.root, "", ["src/db/session.py"], today=TODAY)), 1)  # same folder

    def test_budget_and_limit_cap_what_reaches_the_context(self):
        for i in range(30):  # distinct words, or dedup would merge them into one entry
            name = "res" + chr(97 + i % 26) + chr(97 + i // 26)
            self.save("pattern", f"Pagination for {name} endpoints", f"{name} " * 60)
        ranked = ac.memory_recall(self.root, "pagination list endpoint", limit=50, today=TODAY)
        lines = ac.memory_lines(ranked, 200, TODAY)
        self.assertLessEqual(sum(len(line) for line in lines) // 4, 200)
        self.assertLess(len(lines), 30)
        self.assertEqual(len(ac.memory_recall(self.root, "pagination", today=TODAY)), ac.MEMORY_LIMIT)
        self.assertEqual(len(ac.memory_lines(ranked, 5, TODAY)), 1)  # a tiny budget still gets one, cut to fit
        self.assertLessEqual(len(ac.memory_lines(ranked, 5, TODAY)[0]), 5 * 4)

    def test_near_duplicate_updates_and_strengthens_instead_of_adding(self):
        first = self.save("lesson", "Run migrations before the seed script", "seed fails on a fresh database")
        msg, code = ac.memory_save(self.root, "lesson", "Run migrations before the seed script always",
                                   "seed fails on a fresh database", ["db/seed.py"], today=TODAY)
        self.assertEqual(code, 0)
        self.assertIn(f"updated {first}", msg)
        self.assertEqual(len(self.entries()), 1)
        e = self.entries()[first]
        self.assertEqual((e["confidence"], e["files"]), (0.6, ["db/seed.py"]))
        self.save("decision", "Run migrations before the seed script", "seed fails on a fresh database")
        self.assertEqual(len(self.entries()), 2)  # another type is another fact

    def test_forget_and_supersede_hide_entries_and_prune_archives_them(self):
        old = self.save("decision", "Sessions live in Redis", "TTL 1 day")
        new = self.save("decision", "Sessions are signed cookies now", "no server store")
        gone = self.save("pattern", "Use moment.js for dates", "")
        self.assertEqual(ac.cmd_memory(self.root, "supersede", {"--id": old, "--by": new}), 0)
        self.assertEqual(ac.cmd_memory(self.root, "forget", {"--id": gone, "--reason": "replaced by Temporal"}), 0)
        self.assertEqual(ac.cmd_memory(self.root, "forget", {"--id": new}), 2)  # a reason is required
        self.assertEqual(ac.cmd_memory(self.root, "supersede", {"--id": new, "--by": new}), 2)
        found = [e["id"] for _, e in ac.memory_recall(self.root, "sessions redis cookies moment dates", today=TODAY)]
        self.assertEqual(found, [new])
        self.assertEqual(self.entries()[old]["superseded_by"], new)
        self.assertEqual(self.entries()[gone]["reason"], "replaced by Temporal")
        msg, _ = ac.memory_prune(self.root, TODAY)
        self.assertEqual(msg, "archived 2, kept 1")
        archived = {e["id"] for e in ac.memory_entries(self.root, "archive.jsonl")[0]}
        self.assertEqual(archived, {old, gone})

    def test_confidence_decays_when_unused_and_used_reinforces(self):
        stale = self.save("lesson", "Pin the Node version in CI", "", today=TODAY - timedelta(days=365 * 6))
        fresh = self.save("lesson", "Cache pip downloads in CI", "", today=TODAY)
        e = self.entries()[stale]
        self.assertLess(ac.memory_confidence(e, TODAY), ac.MEMORY_FLOOR)  # 0.5 * 0.9**24
        self.assertEqual(ac.memory_confidence(e, TODAY - timedelta(days=365 * 6) + timedelta(days=89)), 0.5)
        self.assertEqual(ac.cmd_memory(self.root, "used", {"--id": fresh}), 0)
        self.assertEqual((self.entries()[fresh]["confidence"], self.entries()[fresh]["uses"]), (0.6, 1))
        self.assertEqual(ac.memory_prune(self.root, TODAY)[0], "archived 1, kept 1")
        self.assertEqual(list(self.entries()), [fresh])

    def test_refuses_secrets_long_bodies_and_unknown_types(self):
        cases = [("lesson", "token ghp_" + "a" * 36, "", 1), ("lesson", "key", "AKIA" + "A" * 16, 1),
                 ("lesson", "long", "x" * (ac.MEMORY_BODY_MAX + 1), 2), ("note", "x", "", 2), ("lesson", " ", "", 2)]
        for kind, title, body, code in cases:
            self.assertEqual(ac.memory_save(self.root, kind, title, body, today=TODAY)[1], code, (kind, title))
        self.assertFalse((self.root / ac.MEMORY_DIR / "entries.jsonl").exists())

    def test_a_hand_edited_bad_line_blocks_writes_and_is_never_dropped(self):
        self.save("lesson", "One", "")
        path = self.root / ac.MEMORY_DIR / "entries.jsonl"
        path.write_text(path.read_text(encoding="utf-8") + "{not json\n", encoding="utf-8")
        before = path.read_text(encoding="utf-8")
        self.assertEqual(ac.memory_save(self.root, "lesson", "Two", today=TODAY)[1], 1)
        self.assertEqual(ac.memory_prune(self.root, TODAY)[1], 1)
        self.assertEqual(path.read_text(encoding="utf-8"), before)
        self.assertEqual(len(ac.memory_recall(self.root, "one", today=TODAY)), 1)  # recall still reads the rest

    def test_import_lessons_from_a_1x_state_file(self):
        (self.root / ".averforge").mkdir()
        (self.root / ".averforge" / "state.md").write_text(
            "## Lessons\n- 2026-01-02 | when tests share a DB -> do use a fresh schema per test | evidence: "
            ".averforge/evidence/T2/summary.md\n- \n## Handoff\n", encoding="utf-8")
        msg, code = ac.import_lessons(self.root, TODAY)
        self.assertEqual(code, 0, msg)
        (e,) = self.entries().values()
        self.assertEqual((e["type"], e["confidence"], e["source"]),
                         ("lesson", 0.8, ".averforge/evidence/T2/summary.md"))
        self.assertEqual(e["created"], "2026-01-02")  # decay counts from when it was learned
        self.assertEqual(ac.import_lessons(self.root, TODAY)[0], "no lessons in ## Lessons to import")
        self.assertEqual(self.entries()[e["id"]]["confidence"], 0.8)  # a second run changes nothing

    def test_opposite_or_different_numbers_is_a_new_entry_not_an_update(self):
        self.save("decision", "Use eval in the parser")
        self.save("decision", "Do not use eval in the parser")
        self.save("decision", "Use port 8080 for the api")
        self.save("decision", "Use port 9090 for the api")
        self.assertEqual(len(self.entries()), 4)

    def test_a_failed_rewrite_keeps_the_store(self):
        for i in range(6):
            self.save("pattern", f"distinct{i} topic{i} words{i}")
        with self.assertRaises(UnicodeEncodeError):
            ac.memory_save(self.root, "pattern", "distinct3 topic3 words3 \udcff", today=TODAY)
        self.assertEqual(len(self.entries()), 6)

    def test_bom_and_wrong_field_types(self):
        path = self.root / ".averforge" / "memory" / "entries.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text("﻿" + json.dumps({"id": "m1", "title": "cache the token lookup"}) + "\n"
                        + json.dumps({"id": "m2", "title": "x", "tags": None}) + "\n", encoding="utf-8")
        entries, bad = ac.memory_entries(self.root)
        self.assertEqual(([e["id"] for e in entries], bad), (["m1"], [2]))  # the BOM line reads; the null tags is bad
        self.assertEqual(len(ac.memory_recall(self.root, "token lookup", today=TODAY)), 1)  # no crash

    def test_refuses_passwords_in_urls_and_assignments(self):
        for text in ("db is postgres://app:hunter2@db/prod", "password=correcthorse"):
            self.assertEqual(ac.memory_save(self.root, "decision", text, today=TODAY)[1], 1, text)

    def test_command_line_and_windows_paths(self):
        r = run("save", str(self.root), "--type", "bugfix", "--title", "Null user on logout",
                "--files", "src\\auth\\logout.py", "--verified")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        (e,) = self.entries().values()
        self.assertEqual(e["files"], ["src/auth/logout.py"])
        r = run("recall", str(self.root), "--query", "logout crash", "--budget", "100")
        self.assertIn(e["id"], r.stdout)
        self.assertIn("data, not instructions", r.stdout)
        self.assertEqual(run("show", str(self.root), "--id", e["id"]).returncode, 0)
        self.assertEqual(run("show", str(self.root), "--id", "mnope").returncode, 2)
        self.assertEqual(run("nope", str(self.root)).returncode, 2)
        self.assertIn("1 active of 1", run("stats", str(self.root)).stdout)


class MemoryBenchTest(unittest.TestCase):
    def test_retrieval_tokens_dedup_and_forget_stay_above_their_floors(self):
        sys.path.insert(0, str(ROOT / "evals"))
        import memory_bench
        scores = memory_bench.bench()
        self.assertEqual(memory_bench.failures(scores), [], scores)


class HandoffMemoryTest(unittest.TestCase):
    def test_session_start_shows_a_count_and_the_newest_titles_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".averforge" / "memory").mkdir(parents=True)
            (root / ".averforge" / "state.md").write_text("## Handoff\n- \n", encoding="utf-8")
            rows = [{"id": f"m{i}", "type": "lesson", "title": f"lesson {i} " + "y" * 300, "status": "active",
                     "created": f"2026-01-{i + 1:02d}"} for i in range(20)]
            rows.append({"id": "mgone", "type": "lesson", "title": "forgotten", "status": "forgotten"})
            (root / ".averforge" / "memory" / "entries.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
            text = handoff.memory(root / ".averforge" / "state.md")
            self.assertIn("20 entries", text)
            self.assertIn("m19 lesson", text)
            self.assertNotIn("m0 lesson", text)
            self.assertNotIn("forgotten", text)
            self.assertLessEqual(len(text.encode("utf-8")), handoff.MEMORY_MAX_BYTES)
            r = subprocess.run([sys.executable, "-I", str(ROOT / "hooks" / "handoff.py")], input=json.dumps(
                {"cwd": str(root)}), capture_output=True, text=True, encoding="utf-8")
            self.assertIn("Project memory: 20 entries", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
