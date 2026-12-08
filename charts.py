"""Draw the article's SVG charts from results/ (no hand-typed numbers). Usage: python charts.py OUT_DIR"""

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
FONT = "font-family='Helvetica, Arial, sans-serif'"
LABELS = {
    "not_actually_working": "Said done, still broken",
    "style_or_taste": "Works, but looks/reads wrong",
    "misread_task": "Built the wrong thing",
    "incomplete": "Did only part of it",
    "ignored_instruction": "Ignored my instruction",
    "guessed_facts": "Guessed a fact",
    "overbuilt": "Over-engineered",
    "unasked_irreversible": "Commit/delete without asking",
    "scope_creep": "Changed what I didn't ask",
}


def mining_chart():
    m = json.loads((HERE / "results" / "mining_counts.json").read_text())
    corr, rules = m["corrections_by_category"], m["rules_by_category"]
    cats = sorted(LABELS, key=lambda c: -corr.get(c, 0))
    w, top, row = 1200, 150, 52
    h = top + row * len(cats) + 70
    x0, scale = 400, 760 / max(max(corr.values()), max(rules.get(c, 0) for c in cats))
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>",
         f"<rect width='100%' height='100%' fill='#ffffff'/>",
         f"<text x='40' y='60' {FONT} font-size='30' font-weight='700' fill='#111'>"
         f"What I corrected vs. what I wrote rules for</text>",
         f"<text x='40' y='96' {FONT} font-size='19' fill='#555'>{m['corrections_total']} corrections in "
         f"{m['sources']['human_messages']} of my messages to agents, and {m['sources']['rule_lines']} rule lines "
         f"in my AGENTS.md / CLAUDE.md files</text>",
         f"<rect x='{x0}' y='112' width='18' height='18' fill='#e4572e'/>"
         f"<text x='{x0 + 26}' y='127' {FONT} font-size='17' fill='#333'>times I corrected it</text>",
         f"<rect x='{x0 + 230}' y='112' width='18' height='18' fill='#4c78a8'/>"
         f"<text x='{x0 + 256}' y='127' {FONT} font-size='17' fill='#333'>rule lines against it</text>"]
    for i, c in enumerate(cats):
        y = top + i * row
        a, b = corr.get(c, 0), rules.get(c, 0)
        s += [f"<text x='{x0 - 14}' y='{y + 26}' text-anchor='end' {FONT} font-size='19' fill='#222'>{LABELS[c]}</text>",
              f"<rect x='{x0}' y='{y + 6}' width='{max(a * scale, 2)}' height='18' fill='#e4572e'/>",
              f"<text x='{x0 + a * scale + 8}' y='{y + 21}' {FONT} font-size='16' fill='#e4572e'>{a}</text>",
              f"<rect x='{x0}' y='{y + 26}' width='{max(b * scale, 2)}' height='14' fill='#4c78a8'/>",
              f"<text x='{x0 + b * scale + 8}' y='{y + 39}' {FONT} font-size='14' fill='#4c78a8'>{b}</text>"]
    s.append(f"<text x='40' y='{h - 25}' {FONT} font-size='15' fill='#777'>Real sessions before 2026-12-07, "
             f"labelled by Claude Sonnet. {rules.get('domain_specific', 0)} project-specific rule lines and "
             f"{corr.get('other_correction', 0)} 'other' corrections not shown.</text></svg>")
    (OUT / "mistakes-vs-rules.svg").write_text("\n".join(s))


def experiment_chart():
    runs = collections.defaultdict(list)
    for f in (HERE / "results" / "runs").glob("fixverify_*.json"):
        r = json.loads(f.read_text())
        runs[r["cond"]].append(r)
    bars = [("No rule", sum(r["score"]["agent_ran_tests"] for r in runs["baseline"]), len(runs["baseline"]), "#bbb"),
            ("Rule line", sum(r["score"]["agent_ran_tests"] for r in runs["rule"]), len(runs["rule"]), "#4c78a8"),
            ("Stop hook (hook ran them)", sum(r["score"]["hook_ran_tests"] for r in runs["hook"]), len(runs["hook"]),
             "#59a14f")]
    w, h = 1200, 520
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>",
         "<rect width='100%' height='100%' fill='#ffffff'/>",
         f"<text x='40' y='60' {FONT} font-size='30' font-weight='700' fill='#111'>"
         f"One-line bug fix: were the tests run before \"done\"?</text>",
         f"<text x='40' y='96' {FONT} font-size='19' fill='#555'>Claude Sonnet, same repo and task, "
         f"repo has scripts/verify.sh. Runs where the test suite ran:</text>"]
    for i, (name, k, n, col) in enumerate(bars):
        y = 150 + i * 105
        s += [f"<text x='40' y='{y + 40}' {FONT} font-size='22' fill='#222'>{name}</text>",
              f"<rect x='380' y='{y + 10}' width='700' height='48' fill='#f0f0f0'/>",
              f"<rect x='380' y='{y + 10}' width='{700 * k / n if n else 0}' height='48' fill='{col}'/>",
              f"<text x='{1095}' y='{y + 44}' {FONT} font-size='24' font-weight='700' fill='#222'>{k}/{n}</text>"]
    s.append(f"<text x='40' y='{h - 30}' {FONT} font-size='15' fill='#777'>n=3 per condition. "
             f"The fix itself was correct in every run; no run added a regression test.</text></svg>")
    (OUT / "verify-rule-vs-hook.svg").write_text("\n".join(s))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mining_chart()
    experiment_chart()
