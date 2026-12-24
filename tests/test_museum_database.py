#!/usr/bin/env python3
"""Validation tests for the Ban.Tai Tokyo 100 Museum/Zoo/Garden/Factory Database."""

from __future__ import annotations

import csv
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
MDB_DIR = ROOT / "tools" / "museum-database"
DATA_DIR = MDB_DIR / "data"
SOURCE_CSV = DATA_DIR / "source" / "tokyo_100_master.csv"
CONVERTER_PATH = MDB_DIR / "scripts" / "csv_to_json.py"

COMMON_FEE_NOTE = "対象は主に常設展・通常入園です。特別展や最新条件は公式サイトをご確認ください。"
FORBIDDEN_SECONDARY_DOMAINS = (
    "wikipedia.org",
    "jalan.net",
    "walkerplus.com",
    "tripadvisor.",
    "asoview.com",
    "iko-yo.net",
    "timeout.jp",
    "timeout.com",
    "tokyocheapo.com",
    "google.com",
    "yahoo.co.jp",
    "retrip.jp",
    "rurubu.jp",
)

EXPECTED_CATEGORIES = {
    "博物館・歴史・民俗": 20,
    "美術館・工芸・書道・写真": 25,
    "科学館・プラネタリウム": 15,
    "動物園・水族館": 12,
    "庭園・植物園・自然観察園": 14,
    "工場見学・企業ミュージアム": 14,
}


def load_converter():
    spec = importlib.util.spec_from_file_location("csv_to_json", CONVERTER_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def is_forbidden_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(bad in host for bad in FORBIDDEN_SECONDARY_DOMAINS)


class ConverterUnitTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_converter()

    def test_normalize_for_search(self):
        self.assertEqual(self.mod.normalize_for_search("プラネタリウム"), "ぷらねたりうむ")
        self.assertEqual(self.mod.normalize_for_search("ﾌﾟﾗﾈﾀﾘｳﾑ"), "ぷらねたりうむ")
        self.assertEqual(self.mod.normalize_for_search("ＵＥＮＯ　ＺＯＯ"), "ueno zoo")

    def test_split_tags_fullwidth_and_halfwidth(self):
        self.assertEqual(
            self.mod.split_tags("社会（歴史）、理科, 図工・美術，理科"),
            ["社会（歴史）", "理科", "図工・美術"],
        )

    def test_senior_negation_not_badged(self):
        row = {
            "料金帯タグ": "1,000円超",
            "シニア料金・対象年齢": "シニア区分なし",
            "無料デー・各種割引・パス": "障害者手帳で減免あり",
            "子ども・学生料金": "未就学児無料",
            "カテゴリー固有メモ": "",
            "ひとこと紹介・主な特色": "",
        }
        badges = self.mod.extract_fee_badges(row)
        self.assertNotIn("シニア割引・無料目安", badges)
        self.assertIn("子ども無料目安", badges)

    def test_senior_affirmative_badged(self):
        row = {
            "料金帯タグ": "500円以下",
            "シニア料金・対象年齢": "65歳以上 150円",
            "無料デー・各種割引・パス": "毎月第3水曜シルバーデー（65歳以上無料）、都民の日",
            "子ども・学生料金": "小学生以下および都内在住・在学の中学生は無料",
            "カテゴリー固有メモ": "",
            "ひとこと紹介・主な特色": "",
        }
        badges = self.mod.extract_fee_badges(row)
        self.assertIn("シニア割引・無料目安", badges)
        self.assertIn("子ども無料目安", badges)
        self.assertIn("無料デー・シルバーデー目安", badges)

    def test_photo_policy_extraction(self):
        self.assertEqual(
            self.mod.extract_photo_policy("一部OK（フラッシュ・三脚・自撮り棒不可）"),
            "一部OK",
        )
        self.assertEqual(
            self.mod.extract_photo_policy("フラッシュ不可・展示室内は一部撮影可"),
            "一部OK",
        )
        self.assertEqual(
            self.mod.extract_photo_policy("館内撮影不可（外観のみ撮影可）"),
            "一部OK",
        )
        self.assertEqual(
            self.mod.extract_photo_policy("館内撮影不可"),
            "撮影不可",
        )
        self.assertEqual(
            self.mod.extract_photo_policy("全面OK（フラッシュ・他客配慮）"),
            "全面OK",
        )
        self.assertEqual(
            self.mod.extract_photo_policy("フラッシュ不可・三脚不可"),
            "確認中",
        )
        self.assertEqual(self.mod.extract_photo_policy(""), "確認中")

    def test_supports_27_and_29_column_csv(self):
        base_headers = [
            "No.", "施設ID", "施設名", "よみ", "都道府県", "市区町村",
            "施設カテゴリー", "大ジャンル・分野", "運営区分", "ひとこと紹介・主な特色",
            "規模区分", "見学時間の目安", "料金帯タグ", "一般料金（常設展）",
            "子ども・学生料金", "シニア料金・対象年齢", "無料デー・各種割引・パス",
            "予約区分", "最寄り駅・アクセス", "関連教科・学びタグ",
            "一般向け利用シーンタグ", "撮影可否・ルールメモ", "メイン写真パス",
            "カテゴリー固有メモ", "公式サイトURL", "ステータス", "最終確認日",
        ]
        row27 = [
            "1", "sample-museum", "サンプル館", "さんぷるかん", "東京都", "台東区",
            "博物館・歴史・民俗", "歴史・民俗", "公立", "テスト紹介",
            "中規模", "約60分", "", "", "", "", "", "通常予約不要", "上野駅",
            "社会（歴史）", "ひとりゆったり、雨の日OK", "", "", "メモ", "", "一次確認待ち", "",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            csv27 = tdir / "in27.csv"
            with csv27.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(base_headers)
                w.writerow(row27)
            self.mod.convert_csv(csv27, tdir / "out27")
            detail27 = json.loads(
                (tdir / "out27/data/areas/tokyo/items/sample-museum.json").read_text(encoding="utf-8")
            )
            self.assertEqual(detail27["fees"]["generation"]["adult"], "公式サイトにて確認中")
            self.assertEqual(detail27["management"]["source_urls"], [])

            csv29 = tdir / "in29.csv"
            with csv29.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(base_headers + ["料金案内URL", "一次出典URL"])
                row29 = list(row27)
                row29[24] = "https://example.org/"
                row29[25] = "公開中"
                row29[26] = "2026-12-24"
                w.writerow(row29 + ["https://example.org/fee", "https://example.org/ https://example.org/fee"])
            self.mod.convert_csv(csv29, tdir / "out29")
            detail29 = json.loads(
                (tdir / "out29/data/areas/tokyo/items/sample-museum.json").read_text(encoding="utf-8")
            )
            self.assertEqual(detail29["fees"]["url"], "https://example.org/fee")
            self.assertEqual(
                detail29["management"]["source_urls"],
                ["https://example.org/", "https://example.org/fee"],
            )


class MuseumDatabaseDataAndHtmlTest(unittest.TestCase):
    def test_three_layer_json_integrity(self):
        self.assertTrue(SOURCE_CSV.is_file(), "source CSV missing")
        idx = json.loads((DATA_DIR / "index.json").read_text(encoding="utf-8"))
        lst = json.loads((DATA_DIR / "areas" / "tokyo" / "list.json").read_text(encoding="utf-8"))
        items_dir = DATA_DIR / "areas" / "tokyo" / "items"
        item_files = sorted(items_dir.glob("*.json"))

        self.assertEqual(idx["total_count"], 100)
        self.assertEqual(lst["total_count"], 100)
        self.assertEqual(len(lst["items"]), 100)
        self.assertEqual(len(item_files), 100)

        sub_areas = idx["areas"][0]["sub_areas"]
        self.assertEqual(sub_areas["東京23区"], 76)
        self.assertEqual(sub_areas["多摩地域"], 24)

        cat_map = {c["name"]: c["count"] for c in idx["categories"]}
        self.assertEqual(cat_map, EXPECTED_CATEGORIES)

        ids = [it["id"] for it in lst["items"]]
        self.assertEqual(len(ids), len(set(ids)), "duplicate facility IDs")

        for it in lst["items"]:
            self.assertIsNone(it["thumbnail"], f"unexpected thumbnail for {it['id']}")
            detail_path = items_dir / f"{it['id']}.json"
            self.assertTrue(detail_path.is_file(), f"missing detail JSON for {it['id']}")
            detail = json.loads(detail_path.read_text(encoding="utf-8"))
            self.assertEqual(detail["fees"]["common_note"], COMMON_FEE_NOTE)
            self.assertIsNone(detail["photos"]["main"], f"unexpected photo for {it['id']}")

            status = detail["management"]["status"]
            if status in ("公開中", "休館・リニューアル中"):
                official = detail["access"]["official_url"]
                sources = detail["management"]["source_urls"]
                self.assertTrue(
                    official and official.startswith("https://"),
                    f"{it['id']} missing https official_url",
                )
                self.assertFalse(is_forbidden_url(official), f"{it['id']} secondary official_url: {official}")
                self.assertTrue(sources, f"{it['id']} missing source_urls")
                for u in sources:
                    self.assertTrue(u.startswith("https://"), f"{it['id']} invalid source url: {u}")
                    self.assertFalse(is_forbidden_url(u), f"{it['id']} secondary source url: {u}")
                self.assertTrue(
                    re.fullmatch(r"\d{4}-\d{2}-\d{2}", detail["management"]["last_verified"] or ""),
                    f"{it['id']} missing last_verified date",
                )
            else:
                self.assertEqual(status, "一次確認待ち", f"unexpected status for {it['id']}: {status}")
                self.assertEqual(detail["fees"]["generation"]["adult"], "公式サイトにて確認中")
                self.assertEqual(detail["fees"]["generation"]["child_student"], "公式サイトにて確認中")
                self.assertEqual(detail["fees"]["generation"]["senior"], "公式サイトにて確認中")

    def test_html_policies_and_ga4(self):
        html = (MDB_DIR / "index.html").read_text(encoding="utf-8")
        readme = (MDB_DIR / "README.md").read_text(encoding="utf-8")

        self.assertIn(
            '<link rel="canonical" href="https://bantai-education-design.github.io/tools/museum-database/">',
            html,
        )
        self.assertIn("bantai_admin", html)
        self.assertLess(html.find("bantai_admin"), html.find("gtag('config'"))
        self.assertIn(COMMON_FEE_NOTE, html)

        for label, text in (("index.html", html), ("README.md", readme)):
            self.assertNotIn("**", text, f"markdown bold found in {label}")
            self.assertNotIn("いわたい", text, f"wrong reading found in {label}")


if __name__ == "__main__":
    unittest.main()
