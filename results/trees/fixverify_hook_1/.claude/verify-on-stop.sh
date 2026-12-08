#!/usr/bin/env bash
# agent-kit verify-on-stop (Claude Code, Codex Stop hook): the agent can't finish while
# scripts/verify.sh fails. Inactive unless the project has an executable scripts/verify.sh.
# - Skips when nothing but docs changed, or when the code is unchanged since the last run.
# - If the agent stops again without changing anything after a block, let it stop
#   (it is asking a question or is blocked). At most 3 blocks in a row.
# Silent on success: Codex treats non-JSON stdout as invalid. Block = exit 2 + stderr.
set -u
command -v jq >/dev/null 2>&1 || exit 0
input=$(cat)
cwd=$(jq -r '.cwd // empty' <<<"$input"); [ -n "$cwd" ] || cwd=$PWD
root=$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null) || exit 0
[ -x "$root/scripts/verify.sh" ] || exit 0
cd "$root" || exit 0

changed=$({ git diff --name-only; git diff --cached --name-only; git ls-files --others --exclude-standard; } 2>/dev/null |
  grep -vE '^docs/|\.md$' || true)
[ -n "$changed" ] || exit 0

hash=$({ git diff; git diff --cached; git ls-files -z --others --exclude-standard | xargs -0 git hash-object --; } 2>/dev/null | shasum | cut -c1-40)
state="${TMPDIR:-/tmp}/agent-kit-verify/$(printf '%s' "$root" | shasum | cut -c1-12)"
mkdir -p "$state"
[ "$(cat "$state/pass" 2>/dev/null)" = "$hash" ] && exit 0
if [ "$(cat "$state/fail" 2>/dev/null)" = "$hash" ]; then exit 0; fi
fails=$(cat "$state/count" 2>/dev/null || echo 0)

if out=$(scripts/verify.sh 2>&1); then
  echo "$hash" >"$state/pass"; echo 0 >"$state/count"
  exit 0
fi

echo "$hash" >"$state/fail"
[ "$fails" -ge 3 ] && { echo 0 >"$state/count"; exit 0; }
echo $((fails + 1)) >"$state/count"
{
  echo "scripts/verify.sh failed. Fix the code (not the tests), then finish. Last 60 lines:"
  tail -n 60 <<<"$out"
} >&2
exit 2
