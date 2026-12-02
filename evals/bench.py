"""Benchmark statistics for `claude plugin eval` results: mean, spread, pass rate and cost per case and arm.

    python evals/bench.py <result.json>... [--out evals/results/benchmark.json] [--baseline <old benchmark.json>]
                          [--arm <label>]

Pools every run of a case across the given result files (`--json` output of `claude plugin eval`, or its
`aggregate-result.json`), so three files with one run each count as three runs. With `--baseline`, exits 1 when
the plugin arm's mean score, over the cases both benchmarks scored, is lower than the baseline's: the rule a proposal
must pass. `--arm V1` names the plugin arm ("with") after the variant it measured, so benchmarks of variants V0-V4
stay readable side by side; `--baseline` still compares the plugin arms. Tool calls and token counts are averaged
when the result file has them (the eval docs don't name those fields yet, so the usual spellings are tried).
Standard library only.
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def metric(run, *names):
    """The first of `names` found in a run or its `usage` block, else None."""
    for source in (run, run.get("usage") or {}):
        for name in names:
            if isinstance(source.get(name), (int, float)):
                return source[name]
    return None


def mean_of(runs, *names):
    values = [v for v in (metric(r, *names) for r in runs) if v is not None]
    return round(statistics.fmean(values), 1) if values else None


def summarise(runs):
    """Errored runs (the runner refused or crashed) are counted but not scored: they say nothing about the skills."""
    ok = [r for r in runs if not r.get("error")]
    scores = [r.get("score") or 0 for r in ok]
    if not runs:  # an arm the cost cap stopped before it started
        return {"runs": 0, "score_mean": None, "score_sd": None, "pass_rate": None, "errors": 0,
                "cost_mean_usd": 0, "turns_mean": None, "duration_mean_s": None,
                "tool_calls_mean": None, "tokens_in_mean": None, "tokens_out_mean": None}
    return {"runs": len(runs),
            "score_mean": round(statistics.fmean(scores), 4) if scores else None,
            "score_sd": round(statistics.stdev(scores), 4) if len(scores) > 1 else None,
            "pass_rate": round(sum(bool(r.get("passed")) for r in ok) / len(ok), 4) if ok else None,
            "errors": len(runs) - len(ok),
            "cost_mean_usd": round(statistics.fmean((r.get("costUsd") or 0) + (r.get("judgeCostUsd") or 0) for r in runs), 4),
            "turns_mean": round(statistics.fmean(r.get("turns") or 0 for r in runs), 1),
            "duration_mean_s": round(statistics.fmean(r.get("durationSeconds") or 0 for r in runs), 1),
            "tool_calls_mean": mean_of(runs, "toolCalls", "tool_calls", "toolCallCount"),
            "tokens_in_mean": mean_of(runs, "inputTokens", "input_tokens", "tokensIn"),
            "tokens_out_mean": mean_of(runs, "outputTokens", "output_tokens", "tokensOut")}


def benchmark(paths, label=None):
    """{"files", "plugin_arm", "cases": {case: {arm: summary}}, "overall": {arm: summary}, "cost_total_usd"}.

    With `label`, the plugin arm ("with") is reported under that name instead.
    """
    by_case, by_arm, versions, seen = defaultdict(lambda: defaultdict(list)), defaultdict(list), set(), set()
    for p in paths:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        if not isinstance(data.get("cases"), list):  # a benchmark.json picked up by a glob, not a result file
            print(f"skipped {p}: not a `claude plugin eval` result file")
            continue
        versions |= {pl.get("version") for pl in data.get("suite", {}).get("plugins", [])}
        for case in data.get("cases", []):
            for arm, runs in case.get("arms", {}).items():
                arm = label if label and arm == "with" else arm
                by_case[case["name"]][arm] += []  # keep an arm that has no runs
                by_arm[arm] += []
                for r in runs:
                    key = (case["name"], arm, r.get("startedAt") or id(r))
                    if key in seen:  # aggregate-result.json repeats the runs of the --json file
                        continue
                    seen.add(key)
                    by_case[case["name"]][arm].append(r)
                    by_arm[arm].append(r)
    return {"files": [str(p) for p in paths], "plugin_arm": label or "with",
            "plugin_versions": sorted(v for v in versions if v),
            "cases": {c: {a: summarise(r) for a, r in arms.items()} for c, arms in sorted(by_case.items())},
            "overall": {a: summarise(r) for a, r in by_arm.items()},
            "cost_total_usd": round(sum((r.get("costUsd") or 0) + (r.get("judgeCostUsd") or 0)
                                        for runs in by_arm.values() for r in runs), 4)}


def fmt(s):
    if s["score_mean"] is None:
        return f"no scored runs (n={s['runs']}{', all errored' if s['runs'] else ''})"
    sd = f" +/- {s['score_sd']:.2f}" if s["score_sd"] is not None else ""
    errors = f", {s['errors']} errored and not scored" if s["errors"] else ""
    extra = "".join(f", {s[k]:g} {name}" for k, name in (("tool_calls_mean", "tool calls"),
                    ("tokens_in_mean", "tokens in"), ("tokens_out_mean", "tokens out")) if s.get(k) is not None)
    return (f"{s['score_mean']:.2f}{sd} (n={s['runs']}, pass {s['pass_rate']:.0%}{errors}, "
            f"${s['cost_mean_usd']:.2f}/run{extra})")


def main(argv):
    opts = {k: argv[argv.index(k) + 1] for k in ("--out", "--baseline", "--arm") if k in argv[:-1]}
    paths = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in opts)]
    if not paths:
        print(__doc__)
        return 2
    b = benchmark(paths, opts.get("--arm"))
    arms = sorted(b["overall"])
    for case, by_arm in b["cases"].items():
        print(f"{case}: " + "; ".join(f"{a} {fmt(by_arm[a])}" for a in arms if a in by_arm))
    print("overall: " + "; ".join(f"{a} {fmt(b['overall'][a])}" for a in arms))
    means = {a: b["overall"][a]["score_mean"] for a in arms}
    plugin = b["plugin_arm"]
    if means.get(plugin) is not None and means.get("without") is not None:
        print(f"plugin effect: {means[plugin] - means['without']:+.2f} mean score")
    print(f"total cost: ${b['cost_total_usd']:.2f}")
    out = Path(opts.get("--out", "evals/results/benchmark.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(b, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    if "--baseline" in opts:
        return compare(json.loads(Path(opts["--baseline"]).read_text(encoding="utf-8")), b)
    return 0


def compare(old, new):
    """Exit code for the proposal rule: 1 if the plugin arm's mean over the cases both benchmarks scored dropped.

    Each case counts once (a case with more runs doesn't weigh more), and only cases scored in both, so a different
    case mix or a case that errored in one run can't pass for a regression.
    """
    score = lambda b, c: b["cases"].get(c, {}).get(b.get("plugin_arm", "with"), {}).get("score_mean")
    shared = [c for c in old["cases"] if score(old, c) is not None and score(new, c) is not None]
    if not shared:
        print("can't compare with the baseline: no case was scored with the plugin in both")
        return 1
    for c in shared:
        if score(new, c) < score(old, c):
            print(f"  {c}: {score(old, c):.2f} -> {score(new, c):.2f}")
    before = statistics.fmean(score(old, c) for c in shared)
    after = statistics.fmean(score(new, c) for c in shared)
    skipped = sorted((set(old["cases"]) | set(new["cases"])) - set(shared))
    print(f"baseline {before:.2f} -> now {after:.2f} over {len(shared)} shared case(s): "
          f"{'worse' if after < before else 'not worse'}" + (f"; not compared: {', '.join(skipped)}" if skipped else ""))
    return 1 if after < before else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
