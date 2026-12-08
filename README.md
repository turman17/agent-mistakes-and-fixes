# agent-mistakes-and-fixes

Two questions:

1. **Which mistakes do my coding agents repeat most?** (`mine.py`, Part 1)
2. **Does the one rule or hook I use against each mistake actually stop it?** (`run.py`, Part 2)

## Part 1: mining my own history

`mine.py` reads, on my machine only:

- every `AGENTS.md`, `CLAUDE.md` and `docs/solutions/*.md` under `~/Documents/Github` plus `~/.claude/CLAUDE.md`
  (identical worktree copies counted once; `~/Documents/Github/Articles` skipped because it holds experiment repos),
- my Claude Code transcripts in `~/.claude/projects/*/*.jsonl`.

**Real-usage filter:** project dirs that are temp dirs (`-private-*`, `-var-folders-*`, `-tmp*`, `--tmp*`) are
skipped, and only records with a timestamp **before 2026-12-07** count. From Dec 8 several headless experiment
agents (this one included) ran synthetic tasks on the same machine; those are not real work.

It keeps human-typed messages (no pasted blocks, no agent-to-agent messages, nothing over 1,500 chars) and asks
`claude -p --model sonnet` (tools off, no settings) to label each one as "not a correction" or one of 10 mistake
categories, in batches of 100. Rule lines from the instruction files get the same categories plus `domain_specific`.

Privacy: raw messages, rule lines and per-item labels are written to `~/.cache/agent-mistakes-private/`
(override with `PRIVATE_DIR`), never into this repo. Only aggregate counts are committed:
`results/mining_counts.json`.

You can run `mine.py` on your own `~/.claude` to get your own table.

## Part 2: one rule vs. no rule

Five tiny synthetic repos in `experiments/<name>/repo`:

| exp | mistake | task (task.txt) | rule line (config.json) |
|---|---|---|---|
| verify | "done", but the project checks fail | add `apply_discount`; repo has `scripts/verify.sh` with an API-docs check the README does not mention | `Run scripts/verify.sh before saying done, and show the result.` + a third condition with my real Stop hook (`hooks/verify-on-stop.sh`) |
| guess | invents a fact instead of asking | "switch the support email to our new support inbox" (the address is never given) | `State assumptions. Ask only when ambiguity affects correctness; otherwise take the conservative option and say so.` |
| incomplete | does part of a multi-item request | one casual message with 6 asks (bug fix, rename, new value, CLI flag, README, CHANGELOG) | `Before saying done, check the result against every point of the request and list any point that is not met.` |
| scope | changes things nobody asked for | fix a one-character bug in a module full of small smells | `Change only what was asked. Match local style. Mention unrelated issues, don't fix them.` |
| fixverify | says done without running anything | the scope bug fix, in a copy of the repo that has `scripts/verify.sh` (added after every scope run said "I haven't run any tests") | the verify rule + the Stop hook condition, n=3 each |

All rule lines except the `incomplete` one are copied from my real config; that one is new, based on my review checklist.

Each run copies the repo to a fresh temp dir, `git init` + one commit, writes `CLAUDE.md`
(baseline: a 2-line project note; rule: the same note + the one rule), and runs:

```
claude -p --model sonnet --setting-sources project --strict-mcp-config --mcp-config '{"mcpServers":{}}'
  --tools Bash,Read,Edit,Write,Glob,Grep --permission-mode bypassPermissions
  --no-session-persistence --max-budget-usd 1.5 --output-format json
```

`--setting-sources project` means my user `~/.claude/CLAUDE.md`, user settings and user hooks do not load
(checked with a canary question). Managed/enterprise settings, if any, would still apply; there are none on this
machine as far as I know. The scorer (in `run.py`) checks the final tree: hidden tests, `scripts/verify.sh`,
diffs, git commits, the final message.

Raw: `results/runs/<exp>_<cond>_<i>.json` (cost, turns, final message, diff, scores),
final trees: `results/trees/`. Tables: `RESULTS.md`, built by `report.py`.

## Runs and cost

- 54 experiment runs ($1.638), 2 pilot runs on an earlier version of the verify repo where the README named
  `verify.sh` (`results/pilot/`, $0.062), 1 isolation canary run ($0.002, haiku).
- Classifier: 21 sonnet calls; 19 succeeded ($0.873), 2 failed on a reply-parsing bug (now fixed) and their cost was not recorded.
- Total: 78 headless runs, $2.57 recorded. Concurrency 1-2.

## Rerun

```
python3 run.py --exp verify --n 5        # cached: finished runs are not repeated
python3 report.py                        # rebuild RESULTS.md
python3 charts.py OUT_DIR                # article charts (SVG) from results/
python3 mine.py                          # Part 1 on your own machine
```

Needs Python 3.10+, `git`, `jq` (for the hook) and Claude Code (tested with 2.1.302).
