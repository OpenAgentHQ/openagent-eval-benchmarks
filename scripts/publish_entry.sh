#!/usr/bin/env bash
# Commit one accepted entry and SUMMARY.md to main.
#
# Usage: publish_entry.sh <issue number>, after issue_event.py --write-entry.
#
# Several entries can be accepted at once. If another one reaches main first,
# start again from the latest main, so that SUMMARY.md counts both.
set -euo pipefail

issue=$1
entry="entries/v1/$issue.json"
saved=$(mktemp)
cp "$entry" "$saved"

for attempt in $(seq 1 20); do
  git fetch -q origin main
  git checkout -q --force -B main FETCH_HEAD
  cp "$saved" "$entry"
  python scripts/summarize.py
  git add entries/v1 SUMMARY.md
  if git diff --cached --quiet; then
    echo "Entry $issue is already published"
    exit 0
  fi
  git commit -q -m "data: publish entry from #$issue"
  if git push -q origin main; then
    echo "Published entry $issue on attempt $attempt"
    exit 0
  fi
  sleep $((RANDOM % 3 + 1))
done

echo "Could not push entry $issue to main" >&2
exit 1
