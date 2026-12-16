#!/usr/bin/env bash
set -euo pipefail
export GITHUB_REPOSITORY=bantai-education-design/bantai-education-design.github.io
head=0123456789012345678901234567890123456789
review='{"user":{"login":"bantai-education-design","type":"User"},"state":"APPROVED","commit_id":"'$head'"}'
gh() { printf '%s\n' "$MOCK"; }
export -f gh
check() { MOCK="$1" bash scripts/check_repair_owner.sh 42 "$head"; }
check "[[$review]]"
for input in '[[]]' "[[${review/APPROVED/DISMISSED}]]" "[[${review/$head/old}]]" "[[${review/User/Bot}]]" "[[${review/bantai-education-design/other}]]" "[[$review],[${review/APPROVED/CHANGES_REQUESTED}]]"; do
  if check "$input"; then echo "unexpected approval"; exit 1; fi
done
echo "Owner approval: 7 cases passed"
