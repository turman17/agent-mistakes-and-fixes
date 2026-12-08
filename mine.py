"""Part 1: mine my own agent history for repeated mistakes.

Usage:
  python mine.py                 # extract, classify with sonnet, write counts
  python mine.py --counts-only   # rebuild results/mining_counts.json from cached labels

Reads (never copied into this repo):
  - ~/.claude/CLAUDE.md and every AGENTS.md / CLAUDE.md / docs/solutions/*.md under ~/Documents/Github
  - ~/.claude/projects/*/*.jsonl  (my Claude Code transcripts)

Filter for "real usage": project dirs that are temp dirs (-private-*, -var-folders-*, -tmp*, --tmp*)
are skipped, and only records with a timestamp before 2026-12-07 count. From Dec 8 on, several
headless experiment agents (this one included) ran synthetic tasks on this machine.
~/Documents/Github/Articles (experiment repos) is skipped when reading instruction files.

Private intermediate files (raw messages, rule lines, per-item labels) go to
PRIVATE_DIR, outside the repo. Only aggregate counts land in results/mining_counts.json.
"""

import argparse
import collections
import glob
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
PRIVATE_DIR = Path(os.environ.get("PRIVATE_DIR", HOME / ".cache" / "agent-mistakes-private"))
OUT = HERE / "results" / "mining_counts.json"
MODEL = "sonnet"
BATCH = 100
CUTOFF = "2026-12-07"  # ISO timestamps compare as strings
TEMP_DIR_PREFIXES = ("-private", "--tmp", "-tmp", "-var-folders")

CATEGORIES = {
    "misread_task": "built or changed the wrong thing, in the wrong place, or misunderstood what was asked",
    "not_actually_working": "said it was done or fixed, but it still does not work / was not tested",
    "incomplete": "did only part of the request, skipped items, stopped early",
    "scope_creep": "changed, added or 'improved' things nobody asked for; touched unrelated code",
    "ignored_instruction": "ignored an explicit instruction or rule given earlier (e.g. which tool, app, env or approach to use)",
    "unasked_irreversible": "committed, pushed, published, deleted, deployed or did another hard-to-undo step without asking",
    "guessed_facts": "invented or assumed a fact (value, name, email, API, data, file location) instead of checking",
    "style_or_taste": "result works but looks or reads wrong: UI/design, formatting, wording, code style, verbosity",
    "overbuilt": "over-engineered, too complex, too slow, unnecessary dependencies or abstractions",
    "other_correction": "a correction of the agent that fits none of the above",
}
RULE_EXTRA = {"domain_specific": "a project/domain-specific technical fact or constraint, not a general agent mistake"}

CORRECTION_PROMPT = """You label messages a developer typed to an AI coding agent.
For each message decide whether it CORRECTS something the agent did (complains, says it is wrong,
broken, not what was asked, undo, you forgot, etc.). New requests, questions and follow-up tasks
are NOT corrections, even if they contain the word "don't".
If it is a correction, pick exactly one category:
{cats}
Reply with JSON only: a list of objects {{"i": <index>, "c": <category or "not_correction">}}, one per message, same order.

Messages:
{items}"""

RULE_PROMPT = """These are rule lines from AGENTS.md / CLAUDE.md files that a developer wrote for AI coding agents.
For each line, pick the ONE category of agent mistake the rule mainly tries to prevent:
{cats}
Reply with JSON only: a list of objects {{"i": <index>, "c": <category>}}, one per line, same order.

Lines:
{items}"""


# ---------- extraction ----------

def instruction_files() -> list[Path]:
    files = [HOME / ".claude" / "CLAUDE.md"]
    for p in (HOME / "Documents" / "Github").rglob("*"):
        if "node_modules" in p.parts or ".git" in p.parts or "Articles" in p.parts:
            continue
        if p.name in ("AGENTS.md", "CLAUDE.md") or (
            p.suffix == ".md" and p.parent.name == "solutions" and p.parent.parent.name == "docs"
        ):
            files.append(p)
    return files


RULE_LINE = re.compile(r"\b(never|don'?t|do not|always|must|avoid|only|before|instead|not )\b", re.I)


def extract_rules() -> tuple[list[str], int]:
    seen_files, seen_lines, rules = set(), set(), []
    for p in instruction_files():
        try:
            text = p.read_text()
        except (OSError, UnicodeDecodeError):
            continue
        h = hashlib.md5(text.encode()).hexdigest()
        if h in seen_files:  # worktrees carry identical copies
            continue
        seen_files.add(h)
        for line in text.splitlines():
            s = line.strip()
            if re.match(r"^([-*]|\d+\.)\s", s) and RULE_LINE.search(s) and s.lower() not in seen_lines:
                seen_lines.add(s.lower())
                rules.append(s[:300])
    return rules, len(seen_files)


def human_text(rec: dict) -> str | None:
    c = rec.get("message", {}).get("content")
    if isinstance(c, list):
        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text") or None
    if not c:
        return None
    origin = rec.get("origin") or {}
    if not ((isinstance(origin, dict) and origin.get("kind") == "human") or rec.get("promptSource") == "typed"):
        return None
    c = re.sub(r"<pasted_content.*?</pasted_content>", " ", c, flags=re.S)
    c = re.sub(r"<pasted_content[^>]*>.*", " ", c, flags=re.S).strip()
    if not c or c.startswith("<") or "[from:" in c or c.startswith("[Request interrupted") or len(c) > 1500:
        return None
    return c


VERIFY_CMD = re.compile(r"(verify\.sh|pytest|go test|cargo test|npm (run )?test|make test|vitest|jest)")


def extract_transcripts() -> tuple[list[str], dict]:
    msgs, sig = [], collections.Counter()
    for f in glob.glob(str(HOME / ".claude" / "projects" / "*" / "*.jsonl")):
        d = Path(f).parent.name
        if d.startswith(TEMP_DIR_PREFIXES):  # headless experiment runs in temp dirs
            sig["skipped_temp_sessions"] += 1
            continue
        sig["sessions"] += 1
        pending = {}  # tool_use_id -> is a test/verify command
        for line in open(f, errors="ignore"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("isSidechain") or str(r.get("timestamp", "")) >= CUTOFF:
                continue
            content = r.get("message", {}).get("content")
            if r.get("type") == "assistant" and isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        sig["agent_tool_calls"] += 1
                        if b.get("name") == "Bash" and VERIFY_CMD.search(str(b.get("input", {}).get("command", ""))):
                            pending[b.get("id")] = True
            if r.get("type") != "user":
                continue
            if isinstance(content, list):
                for b in content:
                    if not (isinstance(b, dict) and b.get("type") == "tool_result"):
                        continue
                    t = json.dumps(b.get("content"))
                    if "doesn't want to proceed with this tool use" in t:
                        sig["rejected_tool_uses"] += 1
                    if pending.pop(b.get("tool_use_id"), False):
                        sig["test_runs"] += 1
                        if b.get("is_error"):
                            sig["test_runs_failed"] += 1
                if any(isinstance(b, dict) and b.get("type") == "text"
                       and str(b.get("text", "")).startswith("[Request interrupted") for b in content):
                    sig["user_interrupts"] += 1
            text = human_text(r)
            if text:
                msgs.append(text)
    sig["human_messages"] = len(msgs)
    return msgs, dict(sig)


# ---------- classification ----------

def ask(prompt: str) -> tuple[list, float]:
    with tempfile.TemporaryDirectory() as cwd:
        proc = subprocess.run(
            ["claude", "-p", "--model", MODEL, "--tools", "", "--setting-sources", "",
             "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
             "--no-session-persistence", "--output-format", "json"],
            input=prompt, capture_output=True, text=True, cwd=cwd, timeout=900,
        )
    out = json.loads(proc.stdout)
    text = out.get("result") or ""
    # The model sometimes answers with a JSON list, sometimes with one object per line.
    objs = [json.loads(o) for o in re.findall(r"\{[^{}]*\}", text)]
    if not objs:
        raise RuntimeError(f"no JSON objects in classifier reply: {text[:500]}")
    return objs, out.get("total_cost_usd", 0.0)


def classify(items: list[str], template: str, cats: dict, cache_file: Path) -> tuple[list[str], float, int]:
    """Label items in batches; labels are cached by text hash so filters can change without re-asking."""
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {"labels": {}, "cost_usd": 0.0, "calls": 0}
    key = lambda t: hashlib.md5(t.encode()).hexdigest()
    todo = list(dict.fromkeys(t for t in items if key(t) not in cache["labels"]))
    cat_text = "\n".join(f"- {k}: {v}" for k, v in cats.items())
    for start in range(0, len(todo), BATCH):
        chunk = todo[start:start + BATCH]
        listing = "\n".join(f"[{i}] {json.dumps(t[:600], ensure_ascii=False)}" for i, t in enumerate(chunk))
        parsed, c = ask(template.format(cats=cat_text, items=listing))
        for x in parsed:
            if 0 <= int(x["i"]) < len(chunk):
                cache["labels"][key(chunk[int(x["i"])])] = x["c"]
        cache["cost_usd"] += c
        cache["calls"] += 1
        cache_file.write_text(json.dumps(cache))
    return [cache["labels"].get(key(t), "unlabeled") for t in items], cache["cost_usd"], cache["calls"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts-only", action="store_true")
    args = ap.parse_args()
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    raw = PRIVATE_DIR / "extracted.json"
    if args.counts_only and raw.exists():
        ex = json.loads(raw.read_text())
    else:
        rules, n_files = extract_rules()
        msgs, sig = extract_transcripts()
        ex = {"rules": rules, "rule_files": n_files, "messages": msgs, "signals": sig}
        raw.write_text(json.dumps(ex, ensure_ascii=False))

    msg_labels, c1, n1 = classify(ex["messages"], CORRECTION_PROMPT, CATEGORIES, PRIVATE_DIR / "msg_label_cache.json")
    rule_labels, c2, n2 = classify(ex["rules"], RULE_PROMPT, {**CATEGORIES, **RULE_EXTRA},
                                   PRIVATE_DIR / "rule_label_cache.json")
    (PRIVATE_DIR / "labeled.json").write_text(json.dumps(
        {"messages": list(zip(ex["messages"], msg_labels)), "rules": list(zip(ex["rules"], rule_labels))},
        ensure_ascii=False, indent=1))

    corr = collections.Counter(l for l in msg_labels if l != "not_correction")
    counts = {
        "sources": {"unique_instruction_files": ex["rule_files"], "rule_lines": len(ex["rules"]), **ex["signals"]},
        "corrections_total": sum(corr.values()),
        "corrections_by_category": dict(corr.most_common()),
        "rules_by_category": dict(collections.Counter(rule_labels).most_common()),
        "classifier": {"model": MODEL, "batch": BATCH, "cost_usd": round(c1 + c2, 4),
                       "calls": n1 + n2},
        "filter": {"cutoff_before": CUTOFF, "skipped_project_dir_prefixes": list(TEMP_DIR_PREFIXES),
                   "skipped_repo_dirs": ["~/Documents/Github/Articles"]},
        "categories": CATEGORIES,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(counts, indent=2))
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
