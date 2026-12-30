#!/usr/bin/env python3
"""Integrity, safety, and navigation tests for the 6-city Kyosai Database MVP."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
KDB_DIR = ROOT / "tools" / "kyosai-database"
DATA_PATH = KDB_DIR / "data" / "index.json"
HTML_PATH = KDB_DIR / "index.html"
CSS_PATH = KDB_DIR / "styles.css"
JS_PATH = KDB_DIR / "app.js"

DISCLAIMER = "最新かつ正確な情報は必ず各教育委員会の公式実施要項でご確認ください。"
REQUIRED_ITEM_KEYS = {
    "id",
    "name",
    "kana",
    "region",
    "type",
    "typeKey",
    "officialUrl",
    "examWindow",
    "fiscalYear",
    "sourceStatus",
    "flags",
    "specialTracks",
    "scheduleMemo",
    "fieldNote",
    "relatedTools",
    "verifiedByNote",
    "updatedAt",
}
REQUIRED_FLAG_KEYS = {"earlyExam", "autumnExam", "exemption", "adultTrack", "onlineIct"}
EXPECTED_IDS = [
    "city-01100",
    "city-04100",
    "pref-13",
    "city-23100",
    "city-27100",
    "city-40130",
]
PENDING_ONLY_IDS = {
    "city-01100",
    "city-04100",
    "city-23100",
    "city-27100",
    "city-40130",
}


class KyosaiDatabaseDataTest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    def test_top_level_metadata(self) -> None:
        self.assertEqual(self.data["disclaimer"], DISCLAIMER)
        self.assertEqual(self.data["sourceMeta"]["spreadsheetId"], "1IJWqMCXImJ4W85T45jjGP_HYGkSI_OD3ZGW8rO6v8xo")
        self.assertEqual(set(self.data["flagLabels"].keys()), REQUIRED_FLAG_KEYS)
        self.assertEqual(
            self.data["regions"],
            ["北海道・東北", "関東", "中部", "近畿", "中国・四国", "九州・沖縄"],
        )

    def test_six_municipalities_and_required_fields(self) -> None:
        items = self.data["items"]
        self.assertEqual([item["id"] for item in items], EXPECTED_IDS)
        for item in items:
            missing = REQUIRED_ITEM_KEYS - set(item.keys())
            self.assertFalse(missing, f"{item['id']} missing keys: {missing}")
            self.assertEqual(set(item["flags"].keys()), REQUIRED_FLAG_KEYS)
            parsed = urlparse(item["officialUrl"])
            self.assertEqual(parsed.scheme, "https", f"{item['id']} URL must use https")
            self.assertTrue(parsed.netloc, f"{item['id']} URL must have host")
            self.assertIn(item["region"], self.data["regions"])
            self.assertIn(item["typeKey"], {"prefecture", "designated_city"})
            for tool in item["relatedTools"]:
                url = tool["url"]
                if url.startswith("/"):
                    target = ROOT / url.lstrip("/")
                    self.assertTrue(
                        target.is_file() or (target / "index.html").is_file(),
                        f"Missing related tool target: {url}",
                    )

    def test_pending_flags_preserved_verbatim(self) -> None:
        by_id = {item["id"]: item for item in self.data["items"]}
        for city_id in PENDING_ONLY_IDS:
            for flag_key, val in by_id[city_id]["flags"].items():
                self.assertEqual(val, "要確認", f"{city_id}.{flag_key} must remain 要確認")

        tokyo_flags = by_id["pref-13"]["flags"]
        self.assertIs(tokyo_flags["earlyExam"], True)
        self.assertEqual(tokyo_flags["autumnExam"], "要確認")
        self.assertIs(tokyo_flags["exemption"], True)
        self.assertIs(tokyo_flags["adultTrack"], True)
        self.assertIs(tokyo_flags["onlineIct"], True)

    def test_no_markdown_bold_markers_in_data(self) -> None:
        self.assertNotIn("**", DATA_PATH.read_text(encoding="utf-8"))


class KyosaiDatabaseUiAndSecurityTest(unittest.TestCase):
    def test_html_requirements_and_ga4_exclusion(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        self.assertIn(DISCLAIMER, html)
        self.assertIn("<dialog", html)
        self.assertIn('data-menu-only', html)
        self.assertNotIn("**", html)
        self.assertIn('target="_blank"', html)
        self.assertIn('rel="noopener noreferrer"', html)

        # Ensure bantai_admin exclusion appears before gtag('config')
        ex_idx = html.find("bantai_admin")
        cfg_match = re.search(r"gtag\(\s*['\"]config['\"]", html)
        self.assertGreaterEqual(ex_idx, 0)
        self.assertIsNotNone(cfg_match)
        assert cfg_match is not None
        self.assertLess(ex_idx, cfg_match.start())

    def test_js_xss_safety_and_external_link_attributes(self) -> None:
        js = JS_PATH.read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", js)
        self.assertNotIn("outerHTML", js)
        self.assertNotIn("document.write", js)
        self.assertIn("fetch('./data/index.json'", js)
        self.assertIn("target = '_blank'", js)
        self.assertIn("rel = 'noopener noreferrer'", js)
        self.assertIn("textContent", js)
        self.assertNotIn("**", js)

    def test_css_has_distinct_flag_states_and_dialog(self) -> None:
        css = CSS_PATH.read_text(encoding="utf-8")
        self.assertIn(".kdb-flag--yes", css)
        self.assertIn(".kdb-flag--pending", css)
        self.assertIn("dashed", css)
        self.assertIn(".kdb-dialog::backdrop", css)


class KyosaiDatabaseNavigationTest(unittest.TestCase):
    def test_site_navigation_links_and_ci_guard_preservation(self) -> None:
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/tools/kyosai-database/"', home)

        db_hub = (ROOT / "databases" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/tools/kyosai-database/"', db_hub)
        # Preserve .github/workflows/database-entry-visual-guard.yml exact count
        primary_links = re.findall(r'<a\b[^>]*class="[^"]*\bdb-primary\b[^"]*"', db_hub)
        self.assertEqual(len(primary_links), 7, f"Expected 7 a.db-primary links, found {len(primary_links)}")

        site_js = (ROOT / "assets" / "site.js").read_text(encoding="utf-8")
        self.assertIn('"/tools/kyosai-database/"', site_js)
        self.assertIn("6つの主要データベース", site_js)
        self.assertIn("is-hover", site_js)
        self.assertIn("hoverCloseTimer", site_js)
        self.assertIn("/assets/css/astra-nav.css?v=20261230-dbnav2", site_js)

        nav_css = (ROOT / "assets" / "css" / "astra-nav.css").read_text(encoding="utf-8")
        sub_panel_match = re.search(r"\.bt-bar \.bt-sub-panel\{([^}]+)\}", nav_css)
        self.assertIsNotNone(sub_panel_match)
        assert sub_panel_match is not None
        self.assertIn("top:100%", sub_panel_match.group(1))
        self.assertNotIn("calc(100% + 6px)", sub_panel_match.group(1))
        self.assertIn(".bt-db-group.is-hover>.bt-sub-panel", nav_css)
        self.assertIn(".bt-db-group.is-hover::after", nav_css)

        self.assertNotIn("audience-hubs.css", db_hub)
        self.assertNotIn("databases-gateway-visual.jpg", db_hub)
        self.assertNotIn("choice-school.webp", db_hub)
        self.assertIn('href="/tools/university-database/tokyo/photo-submit/?v=20260904-1500"', db_hub)
        self.assertIn("db-choice--kyosai", db_hub)

        analytics = (ROOT / "assets" / "js" / "analytics-events.js").read_text(encoding="utf-8")
        self.assertIn("/tools/kyosai-database/", analytics)


if __name__ == "__main__":
    unittest.main()
