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

    def test_skips_benchmark_files_and_empty_arms(self):
        a = self.write("a.json", result({"with": [run(1.0)], "without": []}))
        self.main(a)
        code, out = self.main(a, str(self.dir / "benchmark.json"))
        self.assertEqual(code, 0, out)
        self.assertIn("not a `claude plugin eval` result file", out)
        self.assertIn("without no scored runs (n=0)", out)


if __name__ == "__main__":
    unittest.main()
