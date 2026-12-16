#!/usr/bin/env bash
# Called only from trusted main, with a fixed repository and scoped token.
set -euo pipefail
test "$GITHUB_REPOSITORY" = "bantai-education-design/bantai-education-design.github.io"
test "$GITHUB_REF" = refs/heads/main
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$GITHUB_SHA"
prs=$(gh pr list --repo "$GITHUB_REPOSITORY" --base main --state open --limit 100 --json number,headRefName)
test "$(jq length <<<"$prs")" -lt 100
matches=$(jq '[.[] | select(.headRefName | test("^automation/safe-sitemap-[a-f0-9]{12}$"))]' <<<"$prs")
if test "$(jq length <<<"$matches")" -eq 0; then echo 'No repair proposal'; exit 0; fi
test "$(jq length <<<"$matches")" -eq 1
number=$(jq -r '.[0].number' <<<"$matches")
pr=$(gh pr view "$number" --repo "$GITHUB_REPOSITORY" --json headRefOid,headRefName,baseRefName,state,isCrossRepository,files,reviewDecision,statusCheckRollup,isDraft,author)
head=$(jq -r .headRefOid <<<"$pr")
[[ "$head" =~ ^[a-f0-9]{40}$ ]]
jq -e --arg branch "automation/safe-sitemap-${GITHUB_SHA:0:12}" '.headRefName == $branch and .baseRefName == "main" and .state == "OPEN" and .isDraft == false and .isCrossRepository == false and .author.login == "app/github-actions" and (.files | map(.path)) == ["sitemap.xml"]' <<<"$pr" >/dev/null
# Read only the candidate file, never execute any code from the PR.
git fetch --no-tags origin "refs/pull/$number/head"
test "$(git rev-parse FETCH_HEAD)" = "$head"
test "$(git rev-list --parents -n 1 "$head")" = "$head $GITHUB_SHA"
test "$(git diff --name-only "$GITHUB_SHA" "$head")" = sitemap.xml
python scripts/execute_safe_repair.py --output-dir "$RUNNER_TEMP/recheck"
test -f "$RUNNER_TEMP/recheck/sitemap.xml"
git show "$head:sitemap.xml" > "$RUNNER_TEMP/candidate-sitemap.xml"
cmp "$RUNNER_TEMP/recheck/sitemap.xml" "$RUNNER_TEMP/candidate-sitemap.xml"
git apply --check "$RUNNER_TEMP/recheck/repair.patch"
git apply "$RUNNER_TEMP/recheck/repair.patch"
python scripts/weekly_health_audit.py
cmp sitemap.xml "$RUNNER_TEMP/candidate-sitemap.xml"
test "$(git diff --name-only)" = sitemap.xml
# Required repository policy must remain enforced, including administrator access.
protection=$(gh api "repos/$GITHUB_REPOSITORY/branches/main/protection")
jq -e '.required_status_checks.strict == true and (.required_status_checks.contexts | length > 0) and .enforce_admins.enabled == true and .required_pull_request_reviews.required_approving_review_count >= 1 and .required_pull_request_reviews.dismiss_stale_reviews == true and .allow_force_pushes.enabled == false' <<<"$protection" >/dev/null
gh api "repos/$GITHUB_REPOSITORY" --jq '.allow_auto_merge' | grep -Fx true
pr=$(gh pr view "$number" --repo "$GITHUB_REPOSITORY" --json headRefOid,reviewDecision,statusCheckRollup,mergeStateStatus)
if ! jq -e --arg head "$head" '.headRefOid == $head and .reviewDecision == "APPROVED" and .mergeStateStatus == "CLEAN" and ([.statusCheckRollup[] | select(.status == "COMPLETED" and .conclusion == "SUCCESS") | .name] | (index("diagnosis") != null and index("owner-overlap") != null)) and all(.statusCheckRollup[]; (.status == "COMPLETED" and .conclusion == "SUCCESS") or .state == "SUCCESS")' <<<"$pr" >/dev/null; then
  echo 'Awaiting required checks or approval; no merge'; exit 0
fi
test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$GITHUB_SHA"
bash scripts/check_repair_owner.sh "$number" "$head"
gh pr merge "$number" --repo "$GITHUB_REPOSITORY" --auto --squash --match-head-commit "$head"
