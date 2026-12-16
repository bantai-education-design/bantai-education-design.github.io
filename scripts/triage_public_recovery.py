"""Classify repeated public verification failures without changing production."""
import hashlib
import json
import re
import sys
from pathlib import Path
from plan_safe_repairs import plan

def decide(expected, observations):
    digest=hashlib.sha256(expected).hexdigest()
    try:
        state=plan(expected.decode("utf-8"))
        valid=state["urls"]>0 and not state["candidates"]
    except Exception:
        valid=False
    result={"expected_sha256":digest,"automatic_rollback":False,"production_write":False}
    if not valid:
        return dict(result,decision="hold_invalid_source",action="inspect_source_with_maintainer")
    if len(observations)!=2 or any(not isinstance(o,dict) for o in observations):
        return dict(result,decision="hold_missing_evidence",action="repeat_read_only_verification")
    if any(o.get("expected_sha256")!=digest for o in observations):
        return dict(result,decision="hold_changed_or_unavailable_evidence",action="repeat_read_only_verification")
    if observations[-1].get("status")=="verified" and observations[-1].get("public_sha256")==digest:
        return dict(result,decision="recovered",action="retain_source_and_verify")
    hashes=[o.get("public_sha256","") for o in observations]
    if any(not isinstance(h,str) or not re.fullmatch(r"[a-f0-9]{64}",h) or h==digest for h in hashes):
        return dict(result,decision="hold_unavailable_observation",action="check_http_and_retry")
    if hashes[0]!=hashes[1]:
        return dict(result,decision="hold_unstable_publication",action="check_deployment_progress")
    statuses=[o.get("status") for o in observations]
    if statuses[0]==statuses[1] and statuses[0] in ("different_version","public_duplicates","invalid_xml"):
        return dict(result,decision="hold_confirmed_public_mismatch",action="inspect_deployment_and_republish_existing_valid_source_if_authorized")
    return dict(result,decision="hold_unclassified",action="maintainer_review")

def main():
    if len(sys.argv)!=3:
        raise SystemExit("usage: triage_public_recovery.py FIRST_JSON SECOND_JSON")
    observations=[]
    for name in sys.argv[1:]:
        try:
            observations.append(json.loads(Path(name).read_text(encoding="utf-8")))
        except (OSError,ValueError):
            observations.append(None)
    print(json.dumps(decide(Path("sitemap.xml").read_bytes(),observations),ensure_ascii=False))
    return 0

if __name__=="__main__":
    sys.exit(main())
