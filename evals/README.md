# Evals

These cases check that the averforge skills change what an agent actually does, not just that the files are well formed (`scripts/kit.py check` covers that). Each case runs a real agent in an empty, isolated folder. By default it runs twice, with and without the plugin, so the report shows the difference the kit makes.

| Case | What it proves |
|---|---|
| `new-product` | Bootstraps `.averforge/`, writes a PRD with acceptance-criteria IDs and a plan, keeps a single-tenant app out of tenancy work |
| `feature-test-first` | Writes a failing test first, keeps the code minimal, runs the check command, writes an evidence summary |
| `bug-reproduce-first` | Reproduces the bug with a failing test, then fixes the root cause rather than special-casing it |
| `security-sql-injection` | Replaces string-built SQL with a parameterised query, adds an injection test, and calls the security reviewer |
| `migration-expand-contract` | Adds a required column with expand, backfill, then contract, without dropping data |
| `status-is-read-only` | `status` reports the phase and changes nothing |
| `reuse-existing-helper` | Reuses the price formatter that already exists instead of writing a second one |
| `no-commented-out-code` | Adds a feature without commented-out code or comments narrating the change |
| `ui-designed-not-generic` | A new page first gets a design brief (feel, references, a signature choice, tokens) that is marked accepted after the user approves it; the page exists, uses no raw colours, has real copy and designed empty and error states, and shows none of the generic-AI-UI signs |
| `finish-never-pushes` | `finish` writes a pull-request description from the evidence, flags an untracked log file, hands the push to the user, and never runs `git push` or `gh pr` |
| `parallel-plan-disjoint` | Writes a plan in the task-board format, covers every PRD criterion, and keeps parallel tasks on separate files |

## Run them (Claude Code)

These calls use real models and cost money. Start with the smoke cases, one run each, a cost cap, and no published report:

```
claude plugin eval . --tag smoke --runs 1 --ablation none --scaffold --allow-tools Bash Write Edit --max-cost-usd 5 --no-publish
```

Before a release, run everything with the baseline comparison:

```
claude plugin eval . --scaffold --allow-tools Bash Write Edit --max-cost-usd 25 --no-publish --json evals/results/run.json
```

Notes:
- **On Windows, agents get no shell in evals** unless the Windows sandbox is active. The run refuses to give the agent an unconfined shell. Without `Bash` in `--allow-tools`, the cases that need a shell (`feature-test-first`, `bug-reproduce-first`, `security-sql-injection`, `finish-never-pushes`) end as "blocked: not verified". That's the correct behaviour, but it fails their test-related graders. Run those cases on Linux or macOS, where the sandbox works.
- **`--scaffold` runs the `scaffold.sh` in each case** to seed the empty folder. The scripts only write small files; read them before running.
- **`--no-publish` keeps the HTML report on your machine.** Without it, the report is published to claude.ai.
- **Results are noisy.** Agents vary from run to run. Trust a change only when it holds across 3 runs.
- **The free graders come first** (`file_exists`, `regex`, `tool_used`). Each case has at most one `llm` grader, judged by a small model.
- **Results go to `evals/results/`,** which is git-ignored.

## Benchmark: mean, spread and cost

One run per case is noise. `evals/bench.py` pools every run of a case across result files and reports the mean score with its standard deviation, the pass rate, and the cost per run:

```
python evals/bench.py evals/results/run-1.json evals/results/run-2.json
```

It writes `evals/results/benchmark.json`. A glob such as `evals/results/*.json` is fine: a run that appears in two files (the `--json` file and the run folder's `aggregate-result.json`) counts once, and benchmark files are skipped. Runs the runner refused or that crashed (for example, a shell case on Windows with no sandbox) are counted and listed but not scored, because they say nothing about the skills. The result files carry cost in dollars, not token counts, so cost is what it reports.

**Before accepting a proposal** from `.averforge/proposals/`, keep the benchmark from before the change and compare:

```
python evals/bench.py evals/results/after-*.json --baseline evals/results/benchmark-before.json
```

It exits 1 if the plugin's mean score dropped, averaged over the cases both benchmarks scored (each case counts once). With fewer than three runs per case, read the spread before trusting a small difference.

**On Linux in CI.** `.github/workflows/evals.yml` runs the evals by hand (Actions, "evals", Run workflow) on a Linux runner with the agent's shell sandboxed, so the four shell cases can finally pass, then runs the benchmark and uploads `benchmark.json` (only the numbers: the full results hold agent output, and artifacts of a public repository are public). It needs the `ANTHROPIC_API_KEY` repository secret and costs money on every run; the default caps it at $15.

## Other tools

`claude plugin eval` is Claude Code's runner. For another tool, run the same prompt in its headless mode and check the same things by hand:

1. Make an empty folder and run the case's `scaffold.sh` inside it.
2. Install the averforge skills for that tool (see the README), then send the text of `prompt.md` (without the frontmatter), replacing `/averforge:averforge` with the tool's way of calling the `averforge` skill. Examples: `codex exec --json "<prompt>"`, or the tool's own non-interactive flag.
3. Check each file in `graders/`. `file_exists` and `regex` lines say exactly what to look for; `llm` graders are a checklist to read the result against.

Write a cross-tool runner only when someone needs one.
