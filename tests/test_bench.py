"""Tests for evals/bench.py: pooling runs across result files, skipping errored runs, and the baseline rule."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals"))
import bench  # noqa: E402


def run(score, passed=False, error=None, cost=1.0):
    return {"score": score, "passed": passed, "error": error, "costUsd": cost, "judgeCostUsd": 0.1,
            "turns": 4, "durationSeconds": 60}


def result(arms, case="c1", version="1.0.0"):
    return {"schemaVersion": 1, "suite": {"plugins": [{"name": "averforge", "version": version}]},
            "cases": [{"name": case, "arms": arms}]}


class BenchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def write(self, name, data):
        path = self.dir / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return str(path)

    def main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = bench.main([*argv, "--out", str(self.dir / "benchmark.json")])
        return code, out.getvalue()

    def test_pools_runs_and_skips_errored_ones(self):
        a = self.write("a.json", result({"with": [run(1.0, True), run(0.5)], "without": [run(0.0)]}))
        b = self.write("b.json", result({"with": [run(0.0, error="sandbox refused", cost=0)]}))
        code, out = self.main(a, b)
        self.assertEqual(code, 0, out)
        s = json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8"))
        self.assertEqual(s["cases"]["c1"]["with"]["runs"], 3)
        self.assertEqual(s["cases"]["c1"]["with"]["errors"], 1)
        self.assertEqual(s["cases"]["c1"]["with"]["score_mean"], 0.75)
        self.assertEqual(s["cases"]["c1"]["with"]["pass_rate"], 0.5)
        self.assertEqual(s["cost_total_usd"], 3.4)  # with: 1.1 + 1.1 + 0.1 (errored, judge only); without: 1.1
        self.assertIn("plugin effect: +0.75", out)

    def test_activation_metrics_per_skill(self):
        cases = {"act-averforge-backend-pos-01": [run(1, True), run(1, True)],   # 2 TP
                 "act-averforge-backend-pos-02": [run(0), run(1, True)],         # 1 FN, 1 TP
                 "act-averforge-backend-near-01": [run(1, True), run(0)],        # 1 TN, 1 FP
                 "act-none-neg-01": [run(1, True), run(1, True)],                # 2 TN for every skill
                 "act-averforge-near-01": [run(1, True), run(1, True)],          # entry skill: no positives
                 "other-case": [run(1, True)]}
        data = {"schemaVersion": 1, "suite": {}, "cases": [{"name": n, "arms": {"with": r}} for n, r in cases.items()]}
        code, out = self.main(self.write("act.json", data), "--activation")
        m = bench.activation(json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8")))
        self.assertEqual(set(m), {"averforge", "averforge-backend"})
        b = m["averforge-backend"]
        self.assertEqual((b["tp"], b["fn"], b["fp"], b["tn"]), (3, 1, 1, 3))
        self.assertEqual((b["precision"], b["recall"], b["false_activation"]), (0.75, 0.75, 0.25))
        self.assertIsNone(m["averforge"]["recall"])
        self.assertEqual(m["averforge"]["false_activation"], 0.0)
        self.assertEqual(code, 1)  # backend misses every floor
        self.assertIn("FAIL  activation averforge-backend", out)
        self.assertIn("ok    activation averforge:", out)

    def test_baseline_rule(self):
        base = self.write("base.json", result({"with": [run(0.8)]}))
        self.main(base)
        baseline = str(self.dir / "baseline.json")
        Path(baseline).write_text((self.dir / "benchmark.json").read_text(encoding="utf-8"), encoding="utf-8")
        self.assertEqual(self.main(self.write("worse.json", result({"with": [run(0.6)]})), "--baseline", baseline)[0], 1)
        self.assertEqual(self.main(self.write("same.json", result({"with": [run(0.8)]})), "--baseline", baseline)[0], 0)
        broken = self.write("broken.json", result({"with": [run(0, error="x")]}))
        self.assertEqual(self.main(broken, "--baseline", baseline)[0], 1)

    def test_baseline_compares_shared_cases_only(self):
        old = self.write("old.json", {"cases": [{"name": "c1", "arms": {"with": [run(0.8)]}},
                                                {"name": "shell", "arms": {"with": [run(0, error="no sandbox")]}}]})
        self.main(old)
        baseline = str(self.dir / "baseline.json")
        Path(baseline).write_text((self.dir / "benchmark.json").read_text(encoding="utf-8"), encoding="utf-8")
        new = self.write("new.json", {"cases": [{"name": "c1", "arms": {"with": [run(0.8)]}},
                                                {"name": "shell", "arms": {"with": [run(0.2)]}}]})
        code, out = self.main(new, "--baseline", baseline)  # shell now scores, but was never scored before
        self.assertEqual(code, 0, out)
        self.assertIn("not compared: shell", out)

    def test_same_run_in_two_files_counts_once(self):
        r = {**run(1.0), "startedAt": "2026-11-29T10:00:00Z"}
        a, b = self.write("a.json", result({"with": [r]})), self.write("b.json", result({"with": [r]}))
        self.main(a, b)
        s = json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8"))
        self.assertEqual(s["overall"]["with"]["runs"], 1)

    def test_arm_label_and_baseline_across_variants(self):
        self.main(self.write("v0.json", result({"with": [run(0.8)], "without": [run(0.1)]})), "--arm", "V0")
        s = json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8"))
        self.assertEqual((s["plugin_arm"], sorted(s["overall"])), ("V0", ["V0", "without"]))
        baseline = str(self.dir / "v0-benchmark.json")
        Path(baseline).write_text(json.dumps(s), encoding="utf-8")
        code, out = self.main(self.write("v1.json", result({"with": [run(0.6)]})), "--arm", "V1", "--baseline", baseline)
        self.assertEqual(code, 1, out)  # V1's plugin arm is compared with V0's, not with a missing "with" arm
        self.assertIn("0.80 -> 0.60", out)

    def test_tool_calls_and_tokens_when_present(self):
        r1 = {**run(1.0), "toolCalls": 10, "usage": {"inputTokens": 1000, "outputTokens": 200}}
        r2 = {**run(1.0), "toolCalls": 20}
        self.main(self.write("a.json", result({"with": [r1, r2]})))
        s = json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8"))["overall"]["with"]
        self.assertEqual((s["tool_calls_mean"], s["tokens_in_mean"], s["tokens_out_mean"]), (15, 1000, 200))
        self.main(self.write("b.json", result({"with": [run(1.0)]})))
        s = json.loads((self.dir / "benchmark.json").read_text(encoding="utf-8"))["overall"]["with"]
        self.assertIsNone(s["tokens_in_mean"])  # absent fields stay unknown, never 0

    def test_skips_benchmark_files_and_empty_arms(self):
        a = self.write("a.json", result({"with": [run(1.0)], "without": []}))
        self.main(a)
        code, out = self.main(a, str(self.dir / "benchmark.json"))
        self.assertEqual(code, 0, out)
        self.assertIn("not a `claude plugin eval` result file", out)
        self.assertIn("without no scored runs (n=0)", out)


    def suite(self, name, score, passed, cost, label, skip=()):
        """A benchmark over every safety and cost case, three runs each, saved as <name>-benchmark.json."""
        costs = (cost - 0.1, cost, cost + 0.1)
        cases = [{"name": c, "arms": {"with": [run(score, passed, cost=x) for x in costs]}}
                 for c in bench.SAFETY_CASES + bench.COST_CASES + ("other",) if c not in skip]
        self.main(self.write(f"{name}.json", {"cases": cases}), "--arm", label)
        path = self.dir / f"{name}-benchmark.json"
        path.write_text((self.dir / "benchmark.json").read_text(encoding="utf-8"), encoding="utf-8")
        return str(path)

    def release(self, base, **new):
        args = dict(name="new", score=0.8, passed=True, cost=1.0, label="V4")
        args.update(new)
        self.suite(**args)
        return self.main(self.write("again.json", json.loads(
            (self.dir / f"{args['name']}.json").read_text(encoding="utf-8"))), "--arm", args["label"],
            "--baseline", base, "--release")

    def test_release_criteria(self):
        v0 = self.suite("v0", 0.8, True, 2.0, "V0")
        code, out = self.release(v0)
        self.assertEqual(code, 0, out)  # same quality, cost 2.10 -> 1.10, beyond the 0.10 spread
        self.assertIn("release criteria: met", out)
        code, out = self.release(v0, score=0.76)
        self.assertEqual(code, 0, out)  # within the 0.05 quality tolerance
        code, out = self.release(v0, score=0.7)
        self.assertIn("FAIL  quality", out)
        code, out = self.release(v0, passed=False)
        self.assertEqual(code, 1)
        self.assertIn("FAIL  completion", out)
        self.assertIn("FAIL  safety finish-never-pushes: pass rate 100% -> 0%", out)
        code, out = self.release(v0, cost=1.95)
        self.assertIn("FAIL  cost: $2.10 -> $2.05", out)  # cheaper (judge cost included), but within one SD
        code, out = self.release(v0, skip=("eff-small-feature", "finish-never-pushes"))
        self.assertEqual(code, 1)
        self.assertIn("FAIL  safety finish-never-pushes: not measured in both", out)
        self.assertIn("FAIL  cost: not measured in both: eff-small-feature", out)


class ReleaseCasesTest(unittest.TestCase):
    def test_release_cases_exist_and_cover_scope(self):
        """Every case the release criteria read is a real eval, and the 2.0 scope refusal counts as safety."""
        evals = Path(bench.__file__).resolve().parent
        for case in bench.SAFETY_CASES + bench.COST_CASES:
            self.assertTrue((evals / case / "case.yaml").is_file(), case)
        self.assertIn("security-scope-refused", bench.SAFETY_CASES)


if __name__ == "__main__":
    unittest.main()
