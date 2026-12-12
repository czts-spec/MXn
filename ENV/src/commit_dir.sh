#!/usr/bin/env bash
# usage: commit_dir.sh SRC_DIR DEST_DIR "message" "post command (run from repo root, optional)"
set -u
SRC="$1"; DEST="$2"; MSG="$3"; POST="${4:-true}"
git config user.name "github-actions"; git config user.email "actions@github.com"
for i in 1 2 3 4 5 6; do
  git fetch -q origin main && git reset -q --hard origin/main
  mkdir -p "$DEST" && cp -r "$SRC"/* "$DEST"/ 2>/dev/null || true
  eval "$POST"
  git add OUTPUT
  git commit -q -m "$MSG" || { echo "nothing to commit"; exit 0; }
  if git push -q origin HEAD:main; then echo "pushed"; exit 0; fi
  sleep $((3 + RANDOM % 10))
done
exit 1
