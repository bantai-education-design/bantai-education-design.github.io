"""Fail-closed interlock for automated site writes; no production mutations."""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from verify_public_sitemap import fetch_public
from plan_safe_repairs import plan

def check(expected, observed, previous):
    # A pending duplicate repair may begin from a public file with duplicates.
    # Any mismatch means publication is not verified: stop automated writes.
    if not isinstance(previous, dict) or previous.get("status") != "completed" or previous.get("conclusion") != "success":
        return "blocked_previous_verification"
    if expected != observed:
        return "blocked_public_mismatch"
    if not plan(expected.decode("utf-8"))["urls"]:
        return "blocked_empty_sitemap"
    return "ready"

def main():
    try:
        token=os.environ["GH_TOKEN"]
        url="https://api.github.com/repos/bantai-education-design/bantai-education-design.github.io/actions/workflows/public-sitemap-verification.yml/runs?branch=main&event=schedule&per_page=1"
        req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"BanTai-write-interlock"})
        with urllib.request.urlopen(req,timeout=20) as response:
            runs=json.load(response)["workflow_runs"]
        last=runs[0] if runs else None
        if last:
            from datetime import datetime, timezone
            age=(datetime.now(timezone.utc)-datetime.fromisoformat(last["updated_at"].replace("Z","+00:00"))).total_seconds()
            if not 0<=age<=8*86400:
                last=None
        expected=Path("sitemap.xml").read_bytes()
        status=check(expected,fetch_public(),last)
    except Exception:
        status="blocked_observation_unavailable"
    print(json.dumps({"write_interlock":status}))
    return 0 if status=="ready" else 1

if __name__=="__main__":
    sys.exit(main())
