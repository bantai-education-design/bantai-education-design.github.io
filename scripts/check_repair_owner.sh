#!/usr/bin/env bash
# Read only reviews from the fixed repository. Reject approval of an older revision.
set -euo pipefail
repo=bantai-education-design/bantai-education-design.github.io
[[ "$GITHUB_REPOSITORY" == "$repo" && "$1" =~ ^[1-9][0-9]*$ && "$2" =~ ^[0-9a-f]{40}$ ]]
gh api --paginate --slurp "repos/$repo/pulls/$1/reviews?per_page=100" |
  jq -e --arg head "$2" --arg owner "${repo%%/*}" '
    [ .[][] | select(.user.login == $owner and .user.type == "User")
      | select(.state != "COMMENTED" and .state != "PENDING") ]
    | last | .state == "APPROVED" and .commit_id == $head
  ' >/dev/null
