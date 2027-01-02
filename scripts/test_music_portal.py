#!/usr/bin/env python3
"""Validate Ban.Tai MUSIC portal registry, official records, calendar, events, and generated HTML sync."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "music" / "data"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main() -> int:
    reg = json.loads((DATA_DIR / "registry.json").read_text(encoding="utf-8"))
    cal = json.loads((DATA_DIR / "calendar-2027.json").read_text(encoding="utf-8"))
    evs = json.loads((DATA_DIR / "events-2027.json").read_text(encoding="utf-8"))
    jsdf = json.loads((DATA_DIR / "jsdf-bands.json").read_text(encoding="utf-8"))
    orch = json.loads((DATA_DIR / "orchestras.json").read_text(encoding="utf-8"))

    assert reg["schemaVersion"] == "1.0"
    assert len(reg["genres"]) >= 5

    # Validate Calendar & Events items
    for label, obj in [("calendar", cal), ("events", evs)]:
        assert len(obj["items"]) >= 8, f"{label} needs at least 8 verified items"
        seen_ids = set()
        for it in obj["items"]:
            assert it["id"] not in seen_ids, f"Duplicate {label} id: {it['id']}"
            seen_ids.add(it["id"])
            assert DATE_RE.match(it["startDate"]), f"Invalid startDate in {it['id']}"
            assert DATE_RE.match(it["endDate"]), f"Invalid endDate in {it['id']}"
            assert it["endDate"] >= it["startDate"], f"endDate < startDate in {it['id']}"
            assert it["officialUrl"].startswith("https://"), f"Non-HTTPS officialUrl in {it['id']}"

    assert len(jsdf["guideSections"]) >= 4, "jsdf-bands needs at least 4 guide sections"
    assert len(jsdf["concerts"]) >= 12, "jsdf-bands needs at least 12 verified concerts"
    seen_jsdf = set()
    for c in jsdf["concerts"]:
        assert c["id"] not in seen_jsdf, f"Duplicate jsdf concert id: {c['id']}"
        seen_jsdf.add(c["id"])
        assert c["branch"] in {"gsdf", "msdf", "asdf", "joint"}, f"Invalid branch in {c['id']}"
        assert DATE_RE.match(c["startDate"]) and DATE_RE.match(c["endDate"])
        assert c["endDate"] >= c["startDate"]
        assert c["officialUrl"].startswith("https://"), f"Non-HTTPS officialUrl in {c['id']}"
    for br in jsdf["directory"]:
        for u in br["units"]:
            assert u["url"].startswith("https://"), f"Non-HTTPS directory url in {u['name']}"

    assert len(orch["guideSections"]) >= 4, "orchestras needs at least 4 guide sections"
    assert len(orch["concerts"]) >= 20, "orchestras needs at least 20 verified concerts"
    seen_orch = set()
    for c in orch["concerts"]:
        assert c["id"] not in seen_orch, f"Duplicate orchestra concert id: {c['id']}"
        seen_orch.add(c["id"])
        assert c["area"] in {"tokyo", "regional"}, f"Invalid area in {c['id']}"
        assert DATE_RE.match(c["startDate"]) and DATE_RE.match(c["endDate"])
        assert c["endDate"] >= c["startDate"]
        assert c["officialUrl"].startswith("https://"), f"Non-HTTPS officialUrl in {c['id']}"
    for grp in orch["directory"]:
        for it in grp["items"]:
            assert it["url"].startswith("https://"), f"Non-HTTPS orchestra directory url in {it['name']}"

    published = 0
    total_entries = 0
    for g in reg["genres"]:
        for ed in g.get("editions", []):
            if ed.get("status") != "published":
                continue
            published += 1
            data_path = ROOT / ed["dataFile"]
            assert data_path.is_file(), f"Missing data file: {data_path}"
            data = json.loads(data_path.read_text(encoding="utf-8"))
            assert data["schemaVersion"] == "1.0"
            assert data["genre"]["id"] == g["id"]
            assert data["stats"]["arithmeticMismatches"] == 0

            ev_cnt = len(data["events"])
            div_cnt = 0
            ent_cnt = 0
            for ev in data["events"]:
                assert ev["sourceUrl"].startswith("https://"), f"Missing HTTPS sourceUrl: {ev['id']}"
                for dv in ev["divisions"]:
                    div_cnt += 1
                    assert dv["sourceUrl"].startswith("https://")
                    assert dv["checks"]["sumMismatch"] == 0
                    assert len(dv["rows"]) > 0
                    ent_cnt += len(dv["rows"])

            assert ev_cnt == data["stats"]["events"]
            assert div_cnt == data["stats"]["divisions"]
            assert ent_cnt == data["stats"]["entries"]
            total_entries += ent_cnt

            html_path = ROOT / ed["url"].strip("/") / "index.html"
            html_txt = html_path.read_text(encoding="utf-8")
            assert "**" not in html_txt, f"Markdown bold marker in {html_path}"
            assert "ga-disable-G-KPGJ0R2KXR" in html_txt, f"Missing GA4 self-exclusion in {html_path}"
            assert "/tools/university-database/" not in html_txt, f"University DB link must stay separated from {html_path}"

    assert published >= 9, "Expected all 9 published music record editions"

    for rel in [
        "music/index.html",
        "music/records/index.html",
        "music/preschool/index.html",
        "music/elementary/index.html",
        "music/general/index.html",
        "music/guide/index.html",
        "music/practice/index.html",
        "music/jsdf/index.html",
        "music/orchestras/index.html",
        "music/calendar/index.html",
        "music/events/index.html",
    ]:
        p = ROOT / rel
        assert p.is_file(), f"Missing generated page: {rel}"
        txt = p.read_text(encoding="utf-8")
        assert "**" not in txt, f"Markdown bold marker in {rel}"
        assert "ga-disable-G-KPGJ0R2KXR" in txt, f"Missing GA4 self-exclusion in {rel}"
        assert "/tools/university-database/" not in txt, f"University DB link must stay separated from {rel}"

    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_music_portal.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"build_music_portal.py --check failed:\n{res.stdout}\n{res.stderr}"
    print(f"ALL MUSIC PORTAL TESTS PASSED! (published editions={published}, records={total_entries}, calendar={len(cal['items'])}, events={len(evs['items'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
