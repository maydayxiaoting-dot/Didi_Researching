#!/bin/bash
# Sync this workspace to the personal private GitHub repo.
# Usage: scripts/sync-to-github.sh [--reason "daily"|"major: <summary>"]
# Scope: only this repo -> maydayxiaoting-dot/Didi_Researching, branch main.
# Never force-pushes. Aborts (without pushing) on oversized files or secret-like content.

set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export GIT_TERMINAL_PROMPT=0

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EXPECTED_REMOTE="https://github.com/maydayxiaoting-dot/Didi_Researching.git"
BRANCH="main"
MAX_FILE_BYTES=$((90 * 1024 * 1024))
REASON="daily"
GIT_ID=(-c user.name=maydayxiaoting-dot -c user.email=maydayxiaoting@gmail.com)

while [[ $# -gt 0 ]]; do
  case "$1" in
    --reason) REASON="${2:-daily}"; shift 2 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }

cd "$REPO_DIR"

# Single-run lock
LOCK_DIR="$REPO_DIR/.git/sync.lock"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  log "another sync is running, skip"
  exit 0
fi
trap 'rmdir "$LOCK_DIR" 2>/dev/null || true' EXIT

# Target check
remote_url="$(git remote get-url origin 2>/dev/null || true)"
if [[ "$remote_url" != "$EXPECTED_REMOTE" ]]; then
  log "ABORT: origin is '$remote_url', expected '$EXPECTED_REMOTE'"
  exit 1
fi
current_branch="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$current_branch" != "$BRANCH" ]]; then
  log "ABORT: on branch '$current_branch', expected '$BRANCH'"
  exit 1
fi

git add -A

if git diff --cached --quiet; then
  log "no local changes"
  # Still push if an earlier commit was not pushed.
  if [[ -n "$(git log "origin/$BRANCH..$BRANCH" --oneline 2>/dev/null)" ]]; then
    log "unpushed commits found, pushing"
  else
    exit 0
  fi
else
  # Guard 1: oversized files (GitHub hard limit is 100 MB)
  while IFS= read -r -d '' f; do
    size=$(stat -f %z "$f" 2>/dev/null || echo 0)
    if (( size > MAX_FILE_BYTES )); then
      log "ABORT: '$f' is $((size / 1024 / 1024)) MB (> 90 MB). Add it to .gitignore or split it."
      git reset -q
      exit 1
    fi
  done < <(git diff --cached --name-only --diff-filter=AM -z)

  # Guard 2: secret-like content in added lines
  if git diff --cached -U0 --no-color \
      | grep -E '^\+' | grep -vE '^\+\+\+' \
      | grep -E -i -q \
        -e 'gh[opsu]_[A-Za-z0-9]{20,}' \
        -e 'AKIA[0-9A-Z]{16}' \
        -e 'BEGIN (RSA |OPENSSH |EC |DSA )?PRIVATE KEY' \
        -e '(password|passwd|secret|api[_-]?key|token)[[:space:]]*[:=][[:space:]]*["'"'"']?[A-Za-z0-9/+_.@!#$%^&*-]{8,}' \
        -e '(mysql|mongodb(\+srv)?|postgres(ql)?)://[^[:space:]]*:[^[:space:]@]+@'; then
    log "ABORT: secret-like content found in staged changes. Review with 'git diff --cached', then fix or ignore."
    git reset -q
    exit 1
  fi

  changed=$(git diff --cached --name-only | wc -l | tr -d ' ')
  git "${GIT_ID[@]}" commit -q -m "sync($REASON): $(date '+%Y-%m-%d %H:%M'), $changed files"
  log "committed $changed files ($REASON)"
fi

git -c http.postBuffer=524288000 -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=120 \
  push -u origin "$BRANCH"
log "pushed $(git rev-parse --short HEAD) to origin/$BRANCH"
