#!/usr/bin/env python3
"""Validate Ban.Tai SPORTS official records registry, data schemas, arithmetic checks, and HTML sync."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "sports" / "records" / "data" / "registry.json"


def main() -> int:
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert reg.get("schemaVersion") == "1.0", "Invalid registry schemaVersion"
    assert reg.get("hubUrl") == "/sports/records/", "Invalid hubUrl"
    assert len(reg.get("sports", [])) >= 8, "Expected at least 8 sports in registry"

    published = 0
    for sp in reg["sports"]:
        for ed in sp.get("editions", []):
            if ed.get("status") != "published":
                continue
            published += 1
            data_path = ROOT / ed["dataFile"]
            assert data_path.is_file(), f"Missing data file: {data_path}"
            data = json.loads(data_path.read_text(encoding="utf-8"))

            assert data["schemaVersion"] == "1.0"
            assert data["sport"]["id"] == sp["id"]
            assert data["year"] == ed["year"]
            assert data["verifiedAt"], "verifiedAt is required"
            assert data["coverageNote"], "coverageNote is required"
            assert data["stats"]["arithmeticMismatches"] == 0, "Arithmetic mismatches must be 0"

            ev_count = len(data["events"])
            div_count = 0
            entry_count = 0
            for ev in data["events"]:
                assert ev["sourceUrl"].startswith("https://"), f"Missing HTTPS sourceUrl: {ev['id']}"
                assert len(ev["divisions"]) > 0, f"Event has no divisions: {ev['id']}"
                for div in ev["divisions"]:
                    div_count += 1
                    assert div["sourceUrl"].startswith("https://"), f"Missing division sourceUrl: {ev['id']}/{div['key']}"
                    assert len(div["columns"]) >= 3, f"Division has too few columns: {ev['id']}/{div['key']}"
                    assert len(div["rows"]) > 0, f"Division has no rows: {ev['id']}/{div['key']}"
                    assert div["checks"]["sumMismatch"] == 0, f"Sum mismatch in {ev['id']}/{div['key']}"
                    entry_count += len(div["rows"])

            assert ev_count == data["stats"]["events"], "stats.events mismatch"
            assert div_count == data["stats"]["divisions"], "stats.divisions mismatch"
            assert entry_count == data["stats"]["entries"], "stats.entries mismatch"

            html_path = ROOT / ed["url"].strip("/") / "index.html"
            assert html_path.is_file(), f"Missing generated HTML: {html_path}"
            html_text = html_path.read_text(encoding="utf-8")
            assert "**" not in html_text, f"Markdown bold markers found in {html_path}"
            assert "ga-disable-G-KPGJ0R2KXR" in html_text, f"Missing GA4 self-exclusion in {html_path}"

    assert published >= 1, "At least one published edition is required"
    hub_html = (ROOT / "sports" / "records" / "index.html").read_text(encoding="utf-8")
    assert "**" not in hub_html, "Markdown bold markers found in hub HTML"
    assert "ga-disable-G-KPGJ0R2KXR" in hub_html, "Missing GA4 self-exclusion in hub HTML"

    # Confirm build script --check passes
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_sports_records.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"build_sports_records.py --check failed:\n{res.stdout}\n{res.stderr}"
    print(f"ALL SPORTS RECORDS TESTS PASSED! (published editions={published})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
