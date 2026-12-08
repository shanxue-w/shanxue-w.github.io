#!/usr/bin/env bash
# Refresh Google Scholar citation counts and publish them if they changed.
#
# Run weekly by the Windows scheduled task "Homepage citation refresh" (see
# README). It works in this checkout and only ever commits the three generated
# publication files. It skips the run, changing nothing, when:
#   * the checkout is not on main, or main has unpushed or diverged commits,
#   * those three files have local edits,
#   * GitHub or Google Scholar can't be reached.
# Output is appended to ~/.cache/homepage-citations.log.

set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="${HOME}/.cache/homepage-citations.log"
PY=/usr/bin/python3
GENERATED=(data/publications.json docs/index.md docs/publications.md)
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20"

mkdir -p "$(dirname "$LOG")"
if [ -f "$LOG" ] && [ "$(wc -l <"$LOG")" -gt 1000 ]; then
  tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
fi
exec >>"$LOG" 2>&1
echo "=== $(date '+%Y-%m-%d %H:%M:%S %z')"
trap 'echo "--- done (exit $?)"' EXIT

cd "$REPO" || exit 1
git() { command git --git-dir="$REPO/.git-data" --work-tree="$REPO" "$@"; }

branch="$(git symbolic-ref --short HEAD 2>/dev/null || echo detached)"
if [ "$branch" != main ]; then
  echo "Skipped: checkout is on '$branch', not main."
  exit 0
fi
if ! git diff --quiet HEAD -- "${GENERATED[@]}"; then
  echo "Skipped: publication files have local edits."
  exit 0
fi
if ! git fetch -q origin main; then
  echo "Skipped: could not reach GitHub."
  exit 0
fi
if ! git merge -q --ff-only origin/main; then
  echo "Skipped: local main can't fast-forward to GitHub's main."
  exit 0
fi
if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
  echo "Skipped: local main has commits that aren't on GitHub yet."
  exit 0
fi

if ! "$PY" scripts/update_scholar.py; then
  echo "Google Scholar refused the request; nothing changed."
  exit 0
fi
"$PY" scripts/generate_publications.py || exit 1

if git diff --quiet -- "${GENERATED[@]}"; then
  echo "Citation counts unchanged."
  exit 0
fi

undo() {
  git restore --staged --worktree -- "${GENERATED[@]}"
}
if ! "$PY" -m unittest discover -s tests -p 'test_site_build.py'; then
  echo "Tests failed; changes discarded."
  undo
  exit 1
fi

git commit -q -m "Update Google Scholar citation counts" -- "${GENERATED[@]}" || { undo; exit 1; }
if git push -q origin main; then
  echo "Pushed $(git rev-parse --short HEAD); GitHub Pages will redeploy."
else
  echo "Push failed; commit undone, will retry next week."
  git reset -q --soft HEAD~1
  undo
  exit 1
fi
