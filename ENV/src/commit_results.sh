#!/usr/bin/env bash
# usage: commit_results.sh RESULTS_DIR "commit message"   (robust against concurrent pushes: regenerate from latest main, retry)
set -u
RES="$1"; MSG="$2"
git config user.name "github-actions"; git config user.email "actions@github.com"
for i in 1 2 3 4 5 6; do
  git fetch -q origin main && git reset -q --hard origin/main
  mkdir -p OUTPUT/slabs/raw && cp -r "$RES"/* OUTPUT/slabs/raw/ 2>/dev/null || true
  python3 ENV/src/collect.py OUTPUT/slabs/raw OUTPUT/slabs
  git add OUTPUT
  git commit -q -m "$MSG" || { echo "nothing to commit"; exit 0; }
  if git push -q origin HEAD:main; then echo "pushed"; exit 0; fi
  sleep $((3 + RANDOM % 10))
done
exit 1
