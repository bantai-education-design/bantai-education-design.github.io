"""Generate a recovery candidate only for a proven, isolated automated repair."""
import hashlib
import subprocess
import sys
import json
import re
from pathlib import Path
from execute_safe_repair import repair

def candidate(before, after, current, observation):
    if observation != "confirmed_repair_regression":
        return None, "blocked_unconfirmed_cause"
    if current != after:
        return None, "blocked_later_change"
    expected, result = repair(before)
    if result["status"] != "patch_ready" or expected != after:
        return None, "blocked_unrecognized_repair"
    return before, "candidate_ready"

def validate_candidate(raw):
    """A rollback must itself satisfy the unchanged sitemap policy."""
    from plan_safe_repairs import plan
    import xml.etree.ElementTree as ET
    try:
        diagnosis = plan(raw.decode("utf-8"))
        if not diagnosis["urls"] or diagnosis["candidates"]:
            return "blocked_recovery_health"
    except (ValueError, UnicodeError, ET.ParseError):
        return "blocked_recovery_health"
    return "candidate_requires_full_health_audit"

def evaluate_recovery(before, after, current, observation):
    proposed, status = candidate(before, after, current, observation)
    if proposed is None:
        return None, status
    status = validate_candidate(proposed)
    if status != "candidate_requires_full_health_audit":
        return None, status
    return proposed, status

def git(*args):
    return subprocess.check_output(["git", *args])

def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"[a-f0-9]{40}",sys.argv[1]):
        raise SystemExit("usage: plan_safe_recovery.py MERGE_SHA NEW_OUTPUT_DIRECTORY")
    sha=sys.argv[1]
    out=Path(sys.argv[2]).resolve()
    root=Path(git("rev-parse","--show-toplevel").decode().strip()).resolve()
    if out.is_relative_to(root) or out.exists():
        raise SystemExit("use new output directory outside checkout")
    out.mkdir()
    # No automated inference that a mismatch constitutes a proven regression.
    # This command intentionally produces evidence only, not a production rollback.
    parents=git("rev-list","--parents","-n","1",sha).decode().split()
    if len(parents)!=2 or git("diff-tree","--no-commit-id","--name-only","-r",sha).decode().splitlines()!=["sitemap.xml"]:
        print(json.dumps({"status":"blocked_commit_scope"}))
        return 1
    if git("merge-base","--is-ancestor",sha,"HEAD") != b"":
        raise ValueError("unexpected ancestry result")
    before=git("show",parents[1]+":sitemap.xml")
    after=git("show",sha+":sitemap.xml")
    current=git("show","HEAD:sitemap.xml")
    later=git("log","--format=%H",sha+"..HEAD","--","sitemap.xml").strip()
    if later:
        status="blocked_later_change"
    else:
        # A separate approved diagnosis is required; never fabricate it from HTTP failures.
        _,status=evaluate_recovery(before,after,current,"unconfirmed")
    result={"status":status,"repair_commit":sha,"before_sha256":hashlib.sha256(before).hexdigest(),"after_sha256":hashlib.sha256(after).hexdigest(),"current_sha256":hashlib.sha256(current).hexdigest(),"production_write":False}
    (out/"recovery-evidence.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result))
    return 0

if __name__=="__main__":
    sys.exit(main())
