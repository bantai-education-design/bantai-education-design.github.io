#!/usr/bin/env python3
"""Validation tests for the Ban.Tai Kanto 284 Museum/Zoo/Garden/Factory Database."""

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
SOURCE_CSVS = [
    ("tokyo", "東京都", DATA_DIR / "source" / "tokyo_100_master.csv", 106),
    ("saitama", "埼玉県", DATA_DIR / "source" / "saitama_30_master.csv", 35),
    ("kanagawa", "神奈川県", DATA_DIR / "source" / "kanagawa_30_master.csv", 35),
    ("chiba", "千葉県", DATA_DIR / "source" / "chiba_30_master.csv", 35),
    ("ibaraki", "茨城県", DATA_DIR / "source" / "ibaraki_20_master.csv", 25),
    ("tochigi", "栃木県", DATA_DIR / "source" / "tochigi_20_master.csv", 24),
    ("gunma", "群馬県", DATA_DIR / "source" / "gunma_20_master.csv", 24),
]
# Official sites verified to return HTTP 200 while failing HTTPS handshakes (checked 2026-12-25)
HTTP_ONLY_OFFICIAL_IDS = {
    "bato-hiroshige-museum",  # http://www.hiroshige.bato.tochigi.jp/
}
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
    "博物館・歴史・民俗": 50,
    "美術館・工芸・書道・写真": 55,
    "科学館・プラネタリウム": 36,
    "動物園・水族館": 34,
    "庭園・植物園・自然観察園": 72,
    "工場見学・企業ミュージアム": 37,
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

    def test_open_only_kenmin_day_not_badged(self):
        row = {
            "料金帯タグ": "500円以下",
            "一般料金（常設展）": "一般 300円",
            "シニア料金・対象年齢": "シニア区分なし",
            "無料デー・各種割引・パス": "障害者手帳等保持者と付添1名無料／埼玉県民の日（11月14日）開館",
            "子ども・学生料金": "中学生以下無料",
            "カテゴリー固有メモ": "",
            "ひとこと紹介・主な特色": "",
        }
        badges = self.mod.extract_fee_badges(row)
        self.assertNotIn("無料デー・シルバーデー目安", badges)
        self.assertIn("子ども無料目安", badges)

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

    def test_local_webp_overrides_media_registry(self):
        base_headers = [
            "No.", "施設ID", "施設名", "よみ", "都道府県", "市区町村",
            "施設カテゴリー", "大ジャンル・分野", "運営区分", "ひとこと紹介・主な特色",
            "規模区分", "見学時間の目安", "料金帯タグ", "一般料金（常設展）",
            "子ども・学生料金", "シニア料金・対象年齢", "無料デー・各種割引・パス",
            "予約区分", "最寄り駅・アクセス", "関連教科・学びタグ",
            "一般向け利用シーンタグ", "撮影可否・ルールメモ", "メイン写真パス",
            "カテゴリー固有メモ", "公式サイトURL", "ステータス", "最終確認日",
        ]
        row = [
            "1", "sample-local", "サンプルローカル館", "さんぷるろーかるかん", "東京都", "台東区",
            "博物館・歴史・民俗", "歴史・民俗", "公立", "テスト紹介",
            "中規模", "約60分", "", "", "", "", "", "通常予約不要", "上野駅",
            "社会（歴史）", "ひとりゆったり", "", "", "メモ", "", "一次確認待ち", "",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            csv_file = tdir / "in.csv"
            with csv_file.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(base_headers)
                w.writerow(row)
            out_dir = tdir / "out"
            local_webp = out_dir / "assets" / "images" / "tokyo" / "sample-local" / "main.webp"
            local_webp.parent.mkdir(parents=True, exist_ok=True)
            local_webp.write_bytes(b"RIFFfakeWEBP")
            tokyo_dir = out_dir / "data" / "areas" / "tokyo"
            tokyo_dir.mkdir(parents=True, exist_ok=True)
            (tokyo_dir / "media_registry.json").write_text(
                json.dumps(
                    {
                        "facilities": {
                            "sample-local": {
                                "main": {
                                    "src": "https://upload.wikimedia.org/wikipedia/commons/a/ab/Test.jpg",
                                    "thumb_src": "https://upload.wikimedia.org/wikipedia/commons/a/ab/Test.jpg",
                                    "alt": "Commons test",
                                    "aspect": "展示・見どころ",
                                    "credit": "Author (CC0)",
                                    "license": "CC0",
                                    "source_url": "https://commons.wikimedia.org/wiki/File:Test.jpg",
                                    "rights_status": "verified_commons",
                                },
                                "gallery": [],
                            }
                        }
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            self.mod.convert_csv(csv_file, out_dir)
            detail = json.loads((tokyo_dir / "items" / "sample-local.json").read_text(encoding="utf-8"))
            self.assertEqual(detail["photos"]["main"]["src"], "assets/images/tokyo/sample-local/main.webp")
            self.assertEqual(detail["photos"]["main"]["rights_status"], "self_taken")
            self.assertEqual(len(detail["photos"]["gallery"]), 1)
            self.assertEqual(detail["photos"]["gallery"][0]["rights_status"], "verified_commons")

    def test_classify_area_group_and_operator_group(self):
        self.assertEqual(self.mod.classify_area_group("台東区", "東京都"), "東京23区")
        self.assertEqual(self.mod.classify_area_group("三鷹市", "東京都"), "多摩地域")
        self.assertEqual(self.mod.classify_area_group("さいたま市大宮区", "埼玉県"), "さいたま市")
        self.assertEqual(self.mod.classify_area_group("川越市", "埼玉県"), "川越・所沢・西部")
        self.assertEqual(self.mod.classify_area_group("横浜市中区", "神奈川県"), "横浜")
        self.assertEqual(self.mod.classify_area_group("箱根町", "神奈川県"), "箱根・小田原")
        self.assertEqual(self.mod.classify_area_group("千葉市美浜区", "千葉県"), "千葉市・ベイエリア")
        self.assertEqual(self.mod.classify_area_group("佐倉市", "千葉県"), "北総・東葛・成田")
        self.assertEqual(self.mod.classify_area_group("鴨川市", "千葉県"), "房総・市原・南房総")
        self.assertEqual(self.mod.classify_area_group("水戸市", "茨城県"), "水戸・大洗・笠間")
        self.assertEqual(self.mod.classify_area_group("つくば市", "茨城県"), "つくば・守谷・県南")
        self.assertEqual(self.mod.classify_area_group("坂東市", "茨城県"), "県西・県北")
        self.assertEqual(self.mod.classify_area_group("宇都宮市", "栃木県"), "宇都宮・壬生")
        self.assertEqual(self.mod.classify_area_group("日光市", "栃木県"), "日光・那須・県北")
        self.assertEqual(self.mod.classify_area_group("足利市", "栃木県"), "足利・栃木・県東")
        self.assertEqual(self.mod.classify_area_group("前橋市", "群馬県"), "前橋・高崎")
        self.assertEqual(self.mod.classify_area_group("富岡市", "群馬県"), "富岡・安中・甘楽")
        self.assertEqual(self.mod.classify_area_group("渋川市", "群馬県"), "渋川・吾妻")
        self.assertEqual(self.mod.classify_area_group("桐生市", "群馬県"), "桐生・館林・太田")
        self.assertEqual(self.mod.classify_area_group("伊奈町", "埼玉県"), "北部・秩父")
        self.assertEqual(self.mod.classify_area_group("平塚市", "神奈川県"), "湘南・鎌倉・三浦")
        self.assertEqual(self.mod.classify_area_group("袖ケ浦市", "千葉県"), "房総・市原・南房総")
        self.assertEqual(self.mod.classify_area_group("石岡市", "茨城県"), "つくば・守谷・県南")
        self.assertEqual(self.mod.classify_area_group("那珂市", "茨城県"), "水戸・大洗・笠間")
        self.assertEqual(self.mod.classify_area_group("沼田市", "群馬県"), "渋川・吾妻")
        self.assertEqual(self.mod.classify_area_group("飯能市", "埼玉県"), "川越・所沢・西部")
        self.assertEqual(self.mod.classify_area_group("河内町", "茨城県"), "つくば・守谷・県南")
        self.assertEqual(self.mod.classify_area_group("土浦市", "茨城県"), "つくば・守谷・県南")
        self.assertEqual(self.mod.classify_area_group("下野市", "栃木県"), "宇都宮・壬生")
        self.assertEqual(self.mod.classify_area_group("上野村", "群馬県"), "富岡・安中・甘楽")
        self.assertEqual(self.mod.classify_area_group("藤岡市", "群馬県"), "富岡・安中・甘楽")

        self.assertEqual(self.mod.classify_operator_group("国立"), "国立・国営")
        self.assertEqual(self.mod.classify_operator_group("国営"), "国立・国営")
        self.assertEqual(self.mod.classify_operator_group("都立"), "都県立")
        self.assertEqual(self.mod.classify_operator_group("県立"), "都県立")
        self.assertEqual(self.mod.classify_operator_group("区立"), "区市町村立・公立")
        self.assertEqual(self.mod.classify_operator_group("市立"), "区市町村立・公立")
        self.assertEqual(self.mod.classify_operator_group("公立"), "区市町村立・公立")


class MuseumDatabaseDataAndHtmlTest(unittest.TestCase):
    def _assert_valid_photo(self, fid: str, photo: dict):
        src = photo.get("src") or ""
        rights = photo.get("rights_status")
        if rights == "self_taken":
            self.assertTrue((MDB_DIR / src).is_file(), f"{fid} missing local photo: {src}")
            return
        self.assertEqual(rights, "verified_commons", f"{fid} invalid rights_status: {rights}")
        self.assertTrue(
            src.startswith("https://upload.wikimedia.org/wikipedia/commons/"),
            f"{fid} invalid commons src: {src}",
        )
        self.assertNotIn("?", src, f"{fid} query parameter in commons src: {src}")
        thumb_src = photo.get("thumb_src") or ""
        if thumb_src:
            self.assertNotIn("?", thumb_src, f"{fid} query parameter in commons thumb_src: {thumb_src}")
        self.assertTrue(photo.get("credit"), f"{fid} missing credit")
        lic = (photo.get("license") or "").lower()
        self.assertTrue(
            any(k in lic for k in ("cc0", "cc by", "public domain", "pd")),
            f"{fid} disallowed license: {photo.get('license')}",
        )
        source_url = photo.get("source_url") or ""
        self.assertTrue(
            source_url.startswith("https://commons.wikimedia.org/wiki/"),
            f"{fid} invalid commons source_url: {source_url}",
        )

    def test_three_layer_json_integrity(self):
        import xml.etree.ElementTree as ET

        idx = json.loads((DATA_DIR / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["total_count"], 284)
        self.assertEqual(len(idx["areas"]), 7)
        self.assertTrue((DATA_DIR / "bundle.js").is_file(), "combined data/bundle.js missing")
        self.assertTrue((DATA_DIR / "areas" / "tokyo" / "bundle.js").is_file(), "tokyo compat bundle.js missing")

        cat_map = {c["name"]: c["count"] for c in idx["categories"]}
        self.assertEqual(cat_map, EXPECTED_CATEGORIES)

        self.assertEqual(
            idx["verification_summary"],
            {"open_count": 279, "renovation_count": 4, "pending_count": 1},
        )

        area_meta_map = {a["code"]: a for a in idx["areas"]}
        self.assertEqual(area_meta_map["tokyo"]["sub_areas"]["東京23区"], 80)
        self.assertEqual(area_meta_map["tokyo"]["sub_areas"]["多摩地域"], 26)

        all_ids: list[str] = []
        all_global_nos: list[int] = []
        total_fac_photos = 0
        total_all_photos = 0
        total_fac_diags = 0
        total_all_diags = 0

        for area_code, area_name, csv_path, expected_count in SOURCE_CSVS:
            self.assertTrue(csv_path.is_file(), f"source CSV missing: {csv_path}")
            area_dir = DATA_DIR / "areas" / area_code
            lst = json.loads((area_dir / "list.json").read_text(encoding="utf-8"))
            items_dir = area_dir / "items"
            item_files = sorted(items_dir.glob("*.json"))

            self.assertEqual(lst["area_code"], area_code)
            self.assertEqual(lst["area_name"], area_name)
            self.assertEqual(lst["total_count"], expected_count)
            self.assertEqual(len(lst["items"]), expected_count)
            self.assertEqual(len(item_files), expected_count)

            meta = area_meta_map[area_code]
            self.assertEqual(meta["count"], expected_count)
            self.assertNotIn("その他", meta["sub_areas"], f"{area_code} has unmapped sub_area その他")
            self.assertEqual(sum(meta["sub_areas"].values()), expected_count)

            area_fac_photos = 0
            area_total_photos = 0
            area_fac_diags = 0
            area_total_diags = 0

            for it in lst["items"]:
                all_ids.append(it["id"])
                all_global_nos.append(it["global_no"])
                self.assertEqual(it["area_code"], area_code)
                self.assertEqual(it["prefecture"], area_name)
                self.assertNotEqual(it["area_group"], "その他", f"{it['id']} mapped to その他")

                detail_path = items_dir / f"{it['id']}.json"
                self.assertTrue(detail_path.is_file(), f"missing detail JSON for {it['id']}")
                detail = json.loads(detail_path.read_text(encoding="utf-8"))
                self.assertEqual(detail["fees"]["common_note"], COMMON_FEE_NOTE)
                self.assertEqual(detail["basic"]["area"]["area_code"], area_code)
                self.assertEqual(detail["basic"]["area"]["prefecture"], area_name)

                main_p = detail["photos"]["main"]
                gal_p = detail["photos"]["gallery"]
                all_p = ([main_p] if main_p else []) + list(gal_p)
                self.assertEqual(len(all_p), it["photo_count"], f"{it['id']} photo_count mismatch")
                if all_p:
                    area_fac_photos += 1
                    area_total_photos += len(all_p)
                    self.assertIsNotNone(it["thumbnail"], f"{it['id']} missing thumbnail")
                    for p in all_p:
                        self._assert_valid_photo(it["id"], p)
                else:
                    self.assertIsNone(it["thumbnail"], f"unexpected thumbnail for {it['id']}")

                diags = detail.get("diagrams") or []
                self.assertEqual(len(diags), it["diagram_count"], f"{it['id']} diagram_count mismatch")
                if diags:
                    area_fac_diags += 1
                    area_total_diags += len(diags)
                    for d in diags:
                        svg_path = MDB_DIR / d["src"]
                        self.assertTrue(svg_path.is_file(), f"{it['id']} missing svg: {d['src']}")
                        root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
                        for elem in root.iter():
                            tag = elem.tag.split("}")[-1]
                            if tag in ("text", "tspan"):
                                txt = "".join(elem.itertext())
                                self.assertIsNone(
                                    re.search(r"[A-Za-z]", txt),
                                    f"{it['id']} SVG contains ASCII letters in <{tag}>: {txt!r}",
                                )
                    fg = detail.get("floor_guide")
                    self.assertIsInstance(fg, dict, f"{it['id']} missing floor_guide")
                    self.assertTrue(
                        (fg.get("official_map_url") or "").startswith("https://"),
                        f"{it['id']} invalid official_map_url",
                    )
                    self.assertTrue(fg.get("zones"), f"{it['id']} empty floor_guide.zones")
                    self.assertTrue(
                        re.fullmatch(r"\d{4}-\d{2}-\d{2}", fg.get("verified_at") or ""),
                        f"{it['id']} invalid floor_guide.verified_at",
                    )
                    for su in fg.get("source_urls") or []:
                        self.assertTrue(su.startswith("https://"), f"{it['id']} invalid fg source url: {su}")
                        self.assertFalse(is_forbidden_url(su), f"{it['id']} secondary fg source url: {su}")

                status = detail["management"]["status"]
                if status in ("公開中", "休館・リニューアル中"):
                    self.assertTrue(
                        it["photo_count"] >= 2 or it["diagram_count"] >= 1,
                        f"{it['id']} ({status}) lacks both 2+ photos and diagram",
                    )
                    official = detail["access"]["official_url"]
                    sources = detail["management"]["source_urls"]
                    allowed_schemes = (
                        ("https://", "http://") if it["id"] in HTTP_ONLY_OFFICIAL_IDS else ("https://",)
                    )
                    self.assertTrue(
                        official and official.startswith(allowed_schemes),
                        f"{it['id']} missing allowed-scheme official_url: {official}",
                    )
                    self.assertFalse(is_forbidden_url(official), f"{it['id']} secondary official_url: {official}")
                    self.assertTrue(sources, f"{it['id']} missing source_urls")
                    for u in sources:
                        self.assertTrue(
                            u.startswith(allowed_schemes),
                            f"{it['id']} invalid source url: {u}",
                        )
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

            expected_area_ms = {
                "facilities_with_photos": area_fac_photos,
                "total_photos": area_total_photos,
                "facilities_with_diagrams": area_fac_diags,
                "total_diagrams": area_total_diags,
            }
            self.assertEqual(lst["media_summary"], expected_area_ms)
            self.assertEqual(meta["media_summary"], expected_area_ms)
            total_fac_photos += area_fac_photos
            total_all_photos += area_total_photos
            total_fac_diags += area_fac_diags
            total_all_diags += area_total_diags

        self.assertEqual(len(all_ids), len(set(all_ids)), "duplicate facility IDs across areas")
        self.assertEqual(sorted(all_global_nos), list(range(1, 285)), "global_no not contiguous 1..284")

        expected_ms = {
            "facilities_with_photos": total_fac_photos,
            "total_photos": total_all_photos,
            "facilities_with_diagrams": total_fac_diags,
            "total_diagrams": total_all_diags,
        }
        self.assertEqual(idx["media_summary"], expected_ms)
        self.assertEqual(total_fac_diags, 65)
        self.assertGreaterEqual(total_fac_photos, 263)

        import xml.etree.ElementTree as ET
        for area_code, _, _, _ in SOURCE_CSVS:
            reg_path = DATA_DIR / "areas" / area_code / "diagrams_registry.json"
            reg = json.loads(reg_path.read_text(encoding="utf-8"))
            for fid, entry in reg.items():
                for diag in entry.get("diagrams") or []:
                    svg_path = MDB_DIR / diag["src"]
                    self.assertTrue(svg_path.is_file(), f"missing diagram SVG: {svg_path}")
                    svg_text = svg_path.read_text(encoding="utf-8")
                    self.assertNotIn("**", svg_text, f"markdown bold found in {svg_path}")
                    root = ET.fromstring(svg_text)
                    for elem in root.iter():
                        tag = elem.tag.split("}")[-1]
                        if tag in ("text", "tspan"):
                            txt = "".join(elem.itertext())
                            self.assertIsNone(
                                re.search(r"[A-Za-z]", txt),
                                f"ASCII letter found in <{tag}> of {svg_path}: {txt!r}",
                            )

    def test_html_policies_and_ga4(self):
        html = (MDB_DIR / "index.html").read_text(encoding="utf-8")
        css = (MDB_DIR / "styles.css").read_text(encoding="utf-8")
        readme = (MDB_DIR / "README.md").read_text(encoding="utf-8")
        app_js = (MDB_DIR / "app.js").read_text(encoding="utf-8")

        self.assertIn(
            '<link rel="canonical" href="https://bantai-education-design.github.io/tools/museum-database/">',
            html,
        )
        self.assertIn("bantai_admin", html)
        self.assertLess(html.find("bantai_admin"), html.find("gtag('config'"))
        self.assertIn(COMMON_FEE_NOTE, html)
        self.assertNotIn("innerHTML", app_js, "innerHTML is forbidden in app.js")
        self.assertNotIn(
            ".mdb-card-visual.has-photo::after",
            css,
            "dark photo overlay scrim must not be applied over facility photos",
        )

        checks = [
            ("index.html", html),
            ("README.md", readme),
        ]
        for area_code, _, _, _ in SOURCE_CSVS:
            area_dir = DATA_DIR / "areas" / area_code
            checks.append(
                (f"{area_code}/diagrams_registry.json", (area_dir / "diagrams_registry.json").read_text(encoding="utf-8"))
            )
            checks.append(
                (f"{area_code}/media_registry.json", (area_dir / "media_registry.json").read_text(encoding="utf-8"))
            )

        for label, text in checks:
            self.assertNotIn("**", text, f"markdown bold found in {label}")
            self.assertNotIn("いわたい", text, f"wrong reading found in {label}")


if __name__ == "__main__":
    unittest.main()
