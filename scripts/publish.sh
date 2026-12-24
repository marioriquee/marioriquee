#!/usr/bin/env bash
# Commit only the generated files supplied by the calling workflow.
set -euo pipefail
message="$1"
shift
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git add -- "$@"
if git diff --cached --quiet; then
  echo "Nenhuma alteração."
  exit 0
fi
git commit -m "$message"
branch="$(git branch --show-current)"
# Integrate concurrent manual pushes without overwriting user commits.
for attempt in 1 2 3; do
  git pull --rebase origin "$branch"
  if git push origin "HEAD:$branch"; then
    exit 0
  fi
  sleep 3
done
echo "Não foi possível publicar. Verifique permissões e proteção da branch." >&2
exit 1
