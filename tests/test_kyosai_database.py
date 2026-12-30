#!/usr/bin/env python3
"""Integrity, safety, asset, comparison, and navigation tests for the 6-city Kyosai Database."""

from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
KDB_DIR = ROOT / "tools" / "kyosai-database"
DATA_PATH = KDB_DIR / "data" / "index.json"
HTML_PATH = KDB_DIR / "index.html"
CSS_PATH = KDB_DIR / "styles.css"
JS_PATH = KDB_DIR / "app.js"

DISCLAIMER = "最新かつ正確な情報は必ず各教育委員会の公式実施要項でご確認ください。"
MLIT_ATTRIBUTION = "都道府県シルエットは、国土交通省『国土数値情報（行政区域データ）』を加工して作成しています。"

REQUIRED_ITEM_KEYS = {
    "id",
    "name",
    "kana",
    "region",
    "type",
    "typeKey",
    "prefectureCode",
    "prefectureName",
    "silhouetteUrl",
    "flowerName",
    "flowerLabel",
    "flowerIconUrl",
    "flowerOfficialUrl",
    "officialUrl",
    "examWindow",
    "fiscalYear",
    "sourceStatus",
    "flags",
    "specialTracks",
    "scheduleMemo",
    "fieldNote",
    "examDetails",
    "relatedTools",
    "verifiedByNote",
    "updatedAt",
}
REQUIRED_EXAM_KEYS = {
    "basisFiscalYear",
    "examSummaryTags",
    "recruitmentCategories",
    "applicationMethod",
    "finalResultWindow",
    "firstExam",
    "secondExam",
    "exemptionsAndBonus",
    "upcomingNotice",
    "sources",
}
REQUIRED_FLAG_KEYS = {"earlyExam", "autumnExam", "exemption", "adultTrack", "onlineIct"}
EXPECTED_IDS = [
    "pref-01",
    "city-01100",
    "pref-02",
    "pref-03",
    "pref-04",
    "city-04100",
    "pref-05",
    "pref-06",
    "pref-07",
    "pref-13",
    "city-23100",
    "city-27100",
    "city-40130",
]
EXPECTED_DB_ILLUSTRATIONS = [
    "museum.svg",
    "school.svg",
    "university.svg",
    "kyosai.svg",
    "textbook.svg",
    "analytics.svg",
]


class KyosaiDatabaseDataTest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    def test_top_level_metadata(self) -> None:
        self.assertEqual(self.data["disclaimer"], DISCLAIMER)
        self.assertEqual(self.data["attribution"]["silhouette"], MLIT_ATTRIBUTION)
        self.assertEqual(self.data["sourceMeta"]["spreadsheetId"], "1IJWqMCXImJ4W85T45jjGP_HYGkSI_OD3ZGW8rO6v8xo")
        self.assertEqual(set(self.data["flagLabels"].keys()), REQUIRED_FLAG_KEYS)
        self.assertEqual(
            self.data["regions"],
            ["北海道・東北", "関東", "中部", "近畿", "中国・四国", "九州・沖縄"],
        )

    def test_thirteen_municipalities_exam_details_and_assets(self) -> None:
        items = self.data["items"]
        self.assertEqual([item["id"] for item in items], EXPECTED_IDS)
        for item in items:
            missing = REQUIRED_ITEM_KEYS - set(item.keys())
            self.assertFalse(missing, f"{item['id']} missing keys: {missing}")
            self.assertEqual(set(item["flags"].keys()), REQUIRED_FLAG_KEYS)

            for flag_key, val in item["flags"].items():
                self.assertIn(val, {True, False, "要確認"}, f"{item['id']}.{flag_key} invalid value: {val}")

            for url_key in ("officialUrl", "flowerOfficialUrl"):
                parsed = urlparse(item[url_key])
                self.assertEqual(parsed.scheme, "https", f"{item['id']} {url_key} must use https")
                self.assertTrue(parsed.netloc, f"{item['id']} {url_key} must have host")

            self.assertIn(item["region"], self.data["regions"])
            self.assertIn(item["typeKey"], {"prefecture", "designated_city"})

            # Silhouette SVG exists under assets/images/prefecture-silhouettes/
            sil_url = item["silhouetteUrl"]
            self.assertTrue(sil_url.startswith("/assets/images/prefecture-silhouettes/"))
            sil_path = ROOT / sil_url.lstrip("/")
            self.assertTrue(sil_path.is_file(), f"Missing silhouette SVG: {sil_path}")

            # Flower SVG exists, is lightweight (<= 6000B), valid XML, textless
            flower_url = item["flowerIconUrl"]
            self.assertTrue(flower_url.startswith("./assets/flowers/"))
            flower_path = KDB_DIR / flower_url.lstrip("./")
            self.assertTrue(flower_path.is_file(), f"Missing flower SVG: {flower_path}")
            self.assertLessEqual(flower_path.stat().st_size, 6000, f"Flower SVG too large: {flower_path}")
            raw_svg = flower_path.read_text(encoding="utf-8")
            self.assertNotIn("<text", raw_svg.lower(), f"Flower SVG must not contain text: {flower_path}")
            self.assertNotIn("<tspan", raw_svg.lower(), f"Flower SVG must not contain tspan: {flower_path}")
            root_el = ET.fromstring(raw_svg)
            self.assertTrue(root_el.tag.endswith("svg"), f"Invalid SVG root element: {flower_path}")

            # Exam details structure & primary sources
            details = item["examDetails"]
            missing_exam = REQUIRED_EXAM_KEYS - set(details.keys())
            self.assertFalse(missing_exam, f"{item['id']} examDetails missing keys: {missing_exam}")
            self.assertGreaterEqual(len(details["firstExam"]["subjects"]), 2)
            self.assertGreaterEqual(len(details["secondExam"]["subjects"]), 2)
            self.assertTrue(details["secondExam"]["practicalSubjects"])
            self.assertGreaterEqual(len(details["exemptionsAndBonus"]), 2)
            self.assertGreaterEqual(len(details["sources"]), 1)
            for src in details["sources"]:
                parsed_src = urlparse(src["url"])
                self.assertEqual(parsed_src.scheme, "https", f"{item['id']} source URL must use https")
                self.assertTrue(parsed_src.netloc)

            for tool in item["relatedTools"]:
                url = tool["url"]
                if url.startswith("/"):
                    target = ROOT / url.lstrip("/")
                    self.assertTrue(
                        target.is_file() or (target / "index.html").is_file(),
                        f"Missing related tool target: {url}",
                    )

    def test_verified_and_unconfirmed_flags(self) -> None:
        by_id = {item["id"]: item for item in self.data["items"]}
        # Unconfirmed items remain explicitly 要確認
        self.assertEqual(by_id["city-01100"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["city-01100"]["flags"]["adultTrack"], "要確認")
        self.assertEqual(by_id["city-01100"]["flags"]["onlineIct"], "要確認")
        self.assertEqual(by_id["city-04100"]["flags"]["earlyExam"], "要確認")
        self.assertEqual(by_id["city-04100"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["pref-02"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["pref-03"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["pref-04"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["pref-07"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["pref-13"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["city-23100"]["flags"]["adultTrack"], "要確認")
        self.assertEqual(by_id["city-27100"]["flags"]["autumnExam"], "要確認")
        self.assertEqual(by_id["city-40130"]["flags"]["earlyExam"], "要確認")
        self.assertEqual(by_id["city-40130"]["flags"]["autumnExam"], "要確認")

        # Verified primary-source flags (existing 6 cities)
        self.assertIs(by_id["city-01100"]["flags"]["earlyExam"], True)
        self.assertIs(by_id["city-01100"]["flags"]["exemption"], True)
        self.assertIs(by_id["city-04100"]["flags"]["adultTrack"], True)
        self.assertIs(by_id["city-04100"]["flags"]["onlineIct"], True)
        self.assertIs(by_id["pref-13"]["flags"]["earlyExam"], True)
        self.assertIs(by_id["pref-13"]["flags"]["adultTrack"], True)
        self.assertIs(by_id["city-23100"]["flags"]["autumnExam"], True)
        self.assertIs(by_id["city-23100"]["flags"]["earlyExam"], True)
        self.assertIs(by_id["city-27100"]["flags"]["earlyExam"], True)
        self.assertIs(by_id["city-27100"]["flags"]["onlineIct"], True)
        self.assertIs(by_id["city-40130"]["flags"]["adultTrack"], True)
        self.assertIs(by_id["city-40130"]["flags"]["onlineIct"], True)

        # Verified primary-source flags (7 Hokkaido/Tohoku prefectures)
        for pid in ("pref-01", "pref-02", "pref-03", "pref-04", "pref-05", "pref-06", "pref-07"):
            self.assertIs(by_id[pid]["flags"]["earlyExam"], True, pid)
            self.assertIs(by_id[pid]["flags"]["exemption"], True, pid)
            self.assertIs(by_id[pid]["flags"]["adultTrack"], True, pid)
            self.assertIs(by_id[pid]["flags"]["onlineIct"], True, pid)
        for pid in ("pref-01", "pref-05", "pref-06"):
            self.assertIs(by_id[pid]["flags"]["autumnExam"], True, pid)

    def test_no_markdown_bold_markers_in_data(self) -> None:
        self.assertNotIn("**", DATA_PATH.read_text(encoding="utf-8"))


class KyosaiDatabaseUiAndSecurityTest(unittest.TestCase):
    def test_html_requirements_and_ga4_exclusion(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        self.assertIn(DISCLAIMER, html)
        self.assertIn(MLIT_ATTRIBUTION, html)
        self.assertIn('<dialog id="detailDialog"', html)
        self.assertIn('<dialog id="compareDialog"', html)
        self.assertIn('id="compareTray"', html)
        self.assertIn('id="compareQuickPicks"', html)
        self.assertIn('id="dialogSilhouette"', html)
        self.assertIn('id="dialogFlowerImg"', html)
        self.assertIn('/assets/site.js?v=20261230-dbhub3', html)
        self.assertIn('data-sample-ids="pref-01,city-01100"', html)
        self.assertIn('data-sample-ids="pref-02,pref-03,pref-04,pref-05,pref-06,pref-07"', html)
        self.assertIn('data-menu-only', html)
        self.assertNotIn("<article", html)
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
        self.assertIn("openCompareDialog", js)
        self.assertIn("safeAssetPath", js)
        self.assertNotIn("**", js)

    def test_css_has_distinct_flag_states_emblems_and_dialog(self) -> None:
        css = CSS_PATH.read_text(encoding="utf-8")
        self.assertIn(".kdb-flag--yes", css)
        self.assertIn(".kdb-flag--pending", css)
        self.assertIn("dashed", css)
        self.assertIn(".kdb-dialog::backdrop", css)
        self.assertIn(".kdb-pref-silhouette", css)
        self.assertIn(".kdb-flower-frame", css)
        self.assertIn(".kdb-compare-table", css)
        self.assertIn(".kdb-sample-presets", css)


class KyosaiDatabaseNavigationTest(unittest.TestCase):
    def test_databases_hub_illustrations_are_lightweight_and_textless(self) -> None:
        ill_dir = ROOT / "assets" / "images" / "databases" / "illustrations"
        for filename in EXPECTED_DB_ILLUSTRATIONS:
            svg_path = ill_dir / filename
            self.assertTrue(svg_path.is_file(), f"Missing DB illustration SVG: {svg_path}")
            self.assertLessEqual(svg_path.stat().st_size, 6000, f"Illustration SVG too large: {svg_path}")
            raw_svg = svg_path.read_text(encoding="utf-8")
            self.assertNotIn("<text", raw_svg.lower(), f"Illustration SVG must not contain text: {svg_path}")
            self.assertNotIn("<tspan", raw_svg.lower(), f"Illustration SVG must not contain tspan: {svg_path}")
            root_el = ET.fromstring(raw_svg)
            self.assertTrue(root_el.tag.endswith("svg"), f"Invalid SVG root element: {svg_path}")

    def test_site_navigation_links_and_ci_guard_preservation(self) -> None:
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/tools/kyosai-database/"', home)
        self.assertIn("全国データベース", home)
        self.assertIn("13自治体", home)

        db_hub = (ROOT / "databases" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/tools/kyosai-database/"', db_hub)
        self.assertIn('<h1 id="db-title">全国・地域データベース</h1>', db_hub)
        self.assertIn('id="db-cat-public"', db_hub)
        self.assertIn('id="db-cat-edu"', db_hub)
        self.assertNotIn("**", db_hub)
        self.assertNotIn("東京144大学", db_hub)
        # Preserve .github/workflows/database-entry-visual-guard.yml exact count
        primary_links = re.findall(r'<a\b[^>]*class="[^"]*\bdb-primary\b[^"]*"', db_hub)
        self.assertEqual(len(primary_links), 7, f"Expected 7 a.db-primary links, found {len(primary_links)}")

        site_js = (ROOT / "assets" / "site.js").read_text(encoding="utf-8")
        self.assertIn('"/tools/kyosai-database/"', site_js)
        self.assertIn("全国データベース", site_js)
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
