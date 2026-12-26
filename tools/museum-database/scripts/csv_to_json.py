#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Googleスプレッドシート（CSV書き出し）から公式HP用3層JSONデータを自動生成するスクリプト
Ban.Tai Education Design - 首都圏 博物館・美術館・動物園・庭園・工場見学 総合データベース

東京都（106施設）・埼玉県（35施設）・神奈川県（35施設）・千葉県（35施設）・茨城県（25施設）・栃木県（24施設）・群馬県（24施設）の計284施設に対応。
27列形式（管理シート標準）および29列形式（末尾に「料金案内URL」「一次出典URL」を追加）の両方に対応します。

使い方:
  python3 tools/museum-database/scripts/csv_to_json.py
  （引数省略時は関東1都6県すべてのCSVを変換し、data/index.json・data/areas/{area}/・data/bundle.js を出力）

  python3 tools/museum-database/scripts/csv_to_json.py [input.csv]
  （単一CSV指定時は従来の東京単体互換モードで変換します）
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

AREA_DEFINITIONS: list[tuple[str, str, str]] = [
    ("tokyo", "東京都", "tokyo_100_master.csv"),
    ("saitama", "埼玉県", "saitama_30_master.csv"),
    ("kanagawa", "神奈川県", "kanagawa_30_master.csv"),
    ("chiba", "千葉県", "chiba_30_master.csv"),
    ("ibaraki", "茨城県", "ibaraki_20_master.csv"),
    ("tochigi", "栃木県", "tochigi_20_master.csv"),
    ("gunma", "群馬県", "gunma_20_master.csv"),
]

WARDS_23 = {
    "千代田区", "中央区", "港区", "新宿区", "文京区", "台東区", "墨田区", "江東区",
    "品川区", "目黒区", "大田区", "世田谷区", "渋谷区", "中野区", "杉並区", "豊島区",
    "北区", "荒川区", "板橋区", "練馬区", "足立区", "葛飾区", "江戸川区",
}

SUB_AREA_ORDER: dict[str, list[str]] = {
    "東京都": ["東京23区", "多摩地域"],
    "埼玉県": ["さいたま市", "川越・所沢・西部", "川口・越谷・東部", "北部・秩父"],
    "神奈川県": ["横浜", "川崎・相模原", "湘南・鎌倉・三浦", "箱根・小田原"],
    "千葉県": ["千葉市・ベイエリア", "北総・東葛・成田", "房総・市原・南房総"],
    "茨城県": ["水戸・大洗・笠間", "つくば・守谷・県南", "県西・県北"],
    "栃木県": ["宇都宮・壬生", "日光・那須・県北", "足利・栃木・県東"],
    "群馬県": ["前橋・高崎", "富岡・安中・甘楽", "渋川・吾妻", "桐生・館林・太田"],
}

SUB_AREA_MAP: dict[str, dict[str, str]] = {
    "埼玉県": {
        "川越市": "川越・所沢・西部",
        "所沢市": "川越・所沢・西部",
        "入間市": "川越・所沢・西部",
        "坂戸市": "川越・所沢・西部",
        "飯能市": "川越・所沢・西部",
        "東松山市": "川越・所沢・西部",
        "滑川町": "川越・所沢・西部",
        "川口市": "川口・越谷・東部",
        "越谷市": "川口・越谷・東部",
        "宮代町": "川口・越谷・東部",
        "加須市": "川口・越谷・東部",
        "羽生市": "川口・越谷・東部",
        "行田市": "北部・秩父",
        "北本市": "北部・秩父",
        "伊奈町": "北部・秩父",
        "寄居町": "北部・秩父",
        "長瀞町": "北部・秩父",
    },
    "神奈川県": {
        "鎌倉市": "湘南・鎌倉・三浦",
        "藤沢市": "湘南・鎌倉・三浦",
        "葉山町": "湘南・鎌倉・三浦",
        "横須賀市": "湘南・鎌倉・三浦",
        "平塚市": "湘南・鎌倉・三浦",
        "箱根町": "箱根・小田原",
        "小田原市": "箱根・小田原",
    },
    "千葉県": {
        "市川市": "千葉市・ベイエリア",
        "船橋市": "千葉市・ベイエリア",
        "浦安市": "千葉市・ベイエリア",
        "習志野市": "千葉市・ベイエリア",
        "八千代市": "千葉市・ベイエリア",
        "佐倉市": "北総・東葛・成田",
        "成田市": "北総・東葛・成田",
        "野田市": "北総・東葛・成田",
        "我孫子市": "北総・東葛・成田",
        "栄町": "北総・東葛・成田",
        "芝山町": "北総・東葛・成田",
        "香取市": "北総・東葛・成田",
        "銚子市": "北総・東葛・成田",
        "市原市": "房総・市原・南房総",
        "君津市": "房総・市原・南房総",
        "袖ケ浦市": "房総・市原・南房総",
        "富津市": "房総・市原・南房総",
        "鴨川市": "房総・市原・南房総",
    },
    "茨城県": {
        "水戸市": "水戸・大洗・笠間",
        "大洗町": "水戸・大洗・笠間",
        "笠間市": "水戸・大洗・笠間",
        "那珂市": "水戸・大洗・笠間",
        "ひたちなか市": "水戸・大洗・笠間",
        "つくば市": "つくば・守谷・県南",
        "守谷市": "つくば・守谷・県南",
        "石岡市": "つくば・守谷・県南",
        "阿見町": "つくば・守谷・県南",
        "土浦市": "つくば・守谷・県南",
        "河内町": "つくば・守谷・県南",
        "かすみがうら市": "つくば・守谷・県南",
        "坂東市": "県西・県北",
        "日立市": "県西・県北",
        "北茨城市": "県西・県北",
    },
    "栃木県": {
        "宇都宮市": "宇都宮・壬生",
        "壬生町": "宇都宮・壬生",
        "下野市": "宇都宮・壬生",
        "日光市": "日光・那須・県北",
        "那須町": "日光・那須・県北",
        "大田原市": "日光・那須・県北",
        "那珂川町": "日光・那須・県北",
        "足利市": "足利・栃木・県東",
        "栃木市": "足利・栃木・県東",
        "益子町": "足利・栃木・県東",
        "佐野市": "足利・栃木・県東",
        "茂木町": "足利・栃木・県東",
    },
    "群馬県": {
        "前橋市": "前橋・高崎",
        "高崎市": "前橋・高崎",
        "富岡市": "富岡・安中・甘楽",
        "安中市": "富岡・安中・甘楽",
        "甘楽町": "富岡・安中・甘楽",
        "藤岡市": "富岡・安中・甘楽",
        "上野村": "富岡・安中・甘楽",
        "渋川市": "渋川・吾妻",
        "沼田市": "渋川・吾妻",
        "高山村": "渋川・吾妻",
        "中之条町": "渋川・吾妻",
        "桐生市": "桐生・館林・太田",
        "館林市": "桐生・館林・太田",
        "太田市": "桐生・館林・太田",
    },
}

COMPANION_SET = {
    "ひとりゆったり", "夫婦・大人向け", "家族・親子", "三世代", "学校・団体",
}

STYLE_SET = {
    "雨の日OK", "半日コース", "1日満喫", "散策・自然を楽しむ",
    "体験・試食あり", "写真撮影を楽しめる",
}

CATEGORY_ORDER = [
    "博物館・歴史・民俗",
    "美術館・工芸・書道・写真",
    "科学館・プラネタリウム",
    "動物園・水族館",
    "庭園・植物園・自然観察園",
    "工場見学・企業ミュージアム",
]

COMMON_FEE_NOTE = "対象は主に常設展・通常入園です。特別展や最新条件は公式サイトをご確認ください。"

SENIOR_NEGATIVE_WORDS = (
    "シニア区分なし",
    "シニア割引なし",
    "シニア設定なし",
    "シニア料金なし",
    "シニア対象なし",
    "シニア無料なし",
    "高齢者割引なし",
    "シニア料金の設定なし",
    "シニア割引の設定なし",
)

SENIOR_AFFIRMATIVE_RE = re.compile(
    r"シニア(?:無料|割引|半額|優待)"
    r"|(?:満)?(?:60|65|70|75)歳以上[^。；\n]{0,24}(?:無料|半額|割引|\d+円)"
)

CHILD_FREE_RE = re.compile(
    r"(?:未就学児?童?|小学生以下|小中学生|中学生以下|中学生|高校生以下|満?18歳未満|18歳以下|子ども)"
    r"[^。；\n]{0,30}無料"
)

FREE_DAY_KEYWORDS = (
    "シルバーデー",
    "都民の日",
    "県民の日",
    "市民の日",
    "みどりの日",
    "敬老の日",
    "国際博物館の日",
    "文化の日",
    "こどもの日",
    "無料開園日",
    "無料観覧日",
    "無料開放デー",
    "無料公開",
    "開館記念日",
    "無料入館",
    "無料入苑",
)


def normalize_for_search(text: str) -> str:
    """全角半角・カタカナひらがな・大小文字を正規化して検索用文字列を生成する。"""
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", str(text)).lower()
    out = []
    for ch in s:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        else:
            out.append(ch)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def split_tags(raw: str | None) -> list[str]:
    if not raw:
        return []
    parts = re.split(r"[、,，]", str(raw))
    seen: list[str] = []
    for p in parts:
        p = p.strip()
        if p and p not in seen:
            seen.append(p)
    return seen


def split_urls(raw: str | None, official_url: str | None = None) -> list[str]:
    urls: list[str] = []
    if official_url and re.match(r"^https?://", official_url):
        urls.append(official_url)
    if raw:
        for token in re.split(r"[;；\s]+", str(raw)):
            u = token.strip()
            if u and re.match(r"^https?://", u) and u not in urls:
                urls.append(u)
    return urls


def clean_val(val) -> str:
    if val is None:
        return ""
    s = str(val).strip()
    if s.lower() == "nan":
        return ""
    return s


def classify_area_group(municipality: str, prefecture: str = "東京都") -> str:
    if not municipality:
        return "その他"
    m = municipality.strip()
    if prefecture == "東京都":
        parts = re.split(r"[・/／、,]", m)
        if any(p.strip() in WARDS_23 for p in parts):
            return "東京23区"
        return "多摩地域"
    if prefecture == "埼玉県":
        if m.startswith("さいたま市"):
            return "さいたま市"
        return SUB_AREA_MAP["埼玉県"].get(m, "その他")
    if prefecture == "神奈川県":
        if m.startswith("横浜市"):
            return "横浜"
        if m.startswith("川崎市") or m.startswith("相模原市"):
            return "川崎・相模原"
        return SUB_AREA_MAP["神奈川県"].get(m, "その他")
    if prefecture == "千葉県":
        if m.startswith("千葉市"):
            return "千葉市・ベイエリア"
        return SUB_AREA_MAP["千葉県"].get(m, "その他")
    if prefecture in ("茨城県", "栃木県", "群馬県"):
        return SUB_AREA_MAP[prefecture].get(m, "その他")
    return "その他"


def classify_operator_group(operator: str) -> str:
    if operator in ("国立", "国営"):
        return "国立・国営"
    if operator in ("都立", "県立"):
        return "都県立"
    if operator in ("区立", "市立", "町立", "村立", "公立"):
        return "区市町村立・公立"
    if operator == "私立":
        return "私立"
    if operator == "大学":
        return "大学"
    return "企業・その他"


def split_clauses(text: str) -> list[str]:
    if not text:
        return []
    return [c.strip() for c in re.split(r"[。；;\n／/]", text) if c.strip()]


def has_senior_benefit(senior: str, discount: str, combined: str) -> bool:
    if any(neg in senior for neg in SENIOR_NEGATIVE_WORDS):
        return False
    if any(neg in discount for neg in SENIOR_NEGATIVE_WORDS):
        if not SENIOR_AFFIRMATIVE_RE.search(senior):
            return False
    for clause in split_clauses("。".join([senior, discount])):
        if any(w in clause for w in ("シニア割引なし", "シニア料金なし", "シニア区分なし", "シニア設定なし", "ありません", "ございません")):
            continue
        if SENIOR_AFFIRMATIVE_RE.search(clause):
            return True
    return False


def extract_fee_badges(row: dict) -> list[str]:
    status = clean_val(row.get("ステータス"))
    if status == "一次確認待ち":
        return []

    badges: list[str] = []
    fee_band = clean_val(row.get("料金帯タグ"))
    adult = clean_val(row.get("一般料金（常設展）"))
    child = clean_val(row.get("子ども・学生料金"))
    senior = clean_val(row.get("シニア料金・対象年齢"))
    discount = clean_val(row.get("無料デー・各種割引・パス"))
    memo = clean_val(row.get("カテゴリー固有メモ"))
    summary = clean_val(row.get("ひとこと紹介・主な特色"))
    combined = " ".join([fee_band, adult, child, senior, discount, memo, summary])

    free_adult_source = adult if adult else (summary if fee_band == "無料" else "")
    free_hit = fee_band == "無料" or any(
        kw in free_adult_source
        for kw in ("入館無料", "入園無料", "常設展無料", "入場無料", "見学無料", "観覧無料")
    )
    if free_hit:
        badges.append("入場無料あり")

    if has_senior_benefit(senior, discount, combined):
        badges.append("シニア割引・無料目安")

    child_text = " ".join([child, discount])
    if CHILD_FREE_RE.search(child_text) and "無料なし" not in child_text and "無料ではありません" not in child_text:
        badges.append("子ども無料目安")

    free_day_hit = False
    for clause in split_clauses("。".join([adult, child, senior, discount])):
        if any(neg in clause for neg in ("実施いたしません", "実施なし", "実施せず", "シルバーデーなし", "無料デーなし")):
            continue
        if "開館" in clause and "無料" not in clause and "シルバーデー" not in clause:
            continue
        if any(kw in clause for kw in FREE_DAY_KEYWORDS):
            free_day_hit = True
            break
    if free_day_hit:
        badges.append("無料デー・シルバーデー目安")

    grutto_hit = False
    for clause in split_clauses(discount):
        if "ぐるっとパス" not in clause:
            continue
        if any(neg in clause for neg in ("対象外", "使えません", "利用不可", "非対応", "掲載なし")):
            continue
        grutto_hit = True
        break
    if grutto_hit:
        badges.append("ぐるっとパス対象")

    pass_hit = False
    for clause in split_clauses(discount):
        if "年パス" not in clause and "年間パスポート" not in clause:
            continue
        if any(neg in clause for neg in ("年パスなし", "年間パスポートなし", "対象外", "使えません", "利用不可", "ありません", "ございません", "受付終了", "販売終了")):
            continue
        pass_hit = True
        break
    if pass_hit:
        badges.append("年パスあり")

    return badges


def extract_photo_policy(memo: str) -> str:
    """撮影ルール文面から可否区分を抽出する（機材・場所・時間帯の一時制限を全面撮影不可と誤判定しない）。"""
    if not memo:
        return "確認中"
    if any(kw in memo for kw in ("全面OK", "原則OK", "全面撮影OK", "全面撮影可")):
        return "全面OK"
    if (
        any(
            kw in memo
            for kw in (
                "一部OK", "撮影可", "撮影OK", "撮影は可", "撮影は可能",
                "撮影およびSNS投稿可", "個人撮影は申請不要", "記念写真や風景写真等は申請不要",
                "記念写真や風景写真の撮影は申請不要", "スナップ撮影は申請不要",
                "カメラ使用は可", "に限り可", "を除く", "決められた場所以外",
            )
        )
        or re.search(r"(?:写真|動画|ビデオ|スナップ|ポートレート|記念写真)[^。]*?(?:撮影可|撮影OK|は可|は可能|申請不要|可能)", memo)
        or re.search(r"外観[^。、]*可", memo)
    ):
        return "一部OK"
    if re.search(r"(?:切手|一部|投影中|投映中|展示室以外|上映中|迷惑となる撮影|同意のない職員の撮影)[^。]{0,20}(?:不可|禁止)", memo) and not re.search(r"館内(?:での|は)?(?:写真|動画|撮影)[^。]{0,12}禁止", memo):
        return "確認中"
    if any(
        kw in memo
        for kw in ("館内での写真・動画撮影および模写は禁止", "展示室内での写真・ビデオ撮影・模写は禁止", "撮影不可", "館内撮影禁止", "全面撮影不可", "原則撮影不可", "撮影禁止", "撮影は禁止")
    ):
        return "撮影不可"
    return "確認中"


def build_category_details(category: str, memo: str) -> dict:
    details = {
        "zoo_aquarium": None,
        "garden": None,
        "factory_museum": None,
        "general_memo": memo or None,
    }
    if category == "動物園・水族館":
        details["zoo_aquarium"] = {"memo": memo}
    elif category == "庭園・植物園・自然観察園":
        details["garden"] = {"memo": memo}
    elif category == "工場見学・企業ミュージアム":
        details["factory_museum"] = {"memo": memo}
    return details


def load_media_registry(area_dir: Path) -> dict[str, dict]:
    reg_path = area_dir / "media_registry.json"
    if not reg_path.is_file():
        return {}
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    facs = data.get("facilities")
    return facs if isinstance(facs, dict) else {}


def load_diagrams_registry(area_dir: Path) -> dict[str, dict]:
    reg_path = area_dir / "diagrams_registry.json"
    if not reg_path.is_file():
        return {}
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def resolve_local_photo_path(
    csv_photo_path: str | None,
    fid: str,
    base_dir: Path,
    area_code: str = "tokyo",
) -> str | None:
    if csv_photo_path and (base_dir / csv_photo_path).is_file():
        return csv_photo_path
    default_webp = f"assets/images/{area_code}/{fid}/main.webp"
    if (base_dir / default_webp).is_file():
        return default_webp
    return None


def _build_area_records(
    csv_path: Path,
    base_dir: Path,
    area_code: str,
    area_name: str,
    global_no_start: int = 1,
) -> tuple[list[dict], dict[str, dict], dict[str, int], dict[str, int], dict[str, int], dict[str, int], str]:
    area_dir = base_dir / "data" / "areas" / area_code
    media_registry = load_media_registry(area_dir)
    diagrams_registry = load_diagrams_registry(area_dir)

    items_list: list[dict] = []
    items_detail_map: dict[str, dict] = {}
    category_counts = {c: 0 for c in CATEGORY_ORDER}
    area_group_counts = {g: 0 for g in SUB_AREA_ORDER.get(area_name, [])}
    status_counts = {"open_count": 0, "renovation_count": 0, "pending_count": 0}
    media_counts = {
        "facilities_with_photos": 0,
        "total_photos": 0,
        "facilities_with_diagrams": 0,
        "total_diagrams": 0,
    }
    latest_verified = ""

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            fid = clean_val(row.get("施設ID"))
            name = clean_val(row.get("施設名"))
            if not fid or not name:
                continue

            no_str = clean_val(row.get("No."))
            no_val = int(no_str) if no_str.isdigit() else idx
            global_no = global_no_start + len(items_list)
            kana = clean_val(row.get("よみ"))
            pref = clean_val(row.get("都道府県")) or area_name
            municipality = clean_val(row.get("市区町村"))
            area_group = classify_area_group(municipality, pref)
            category = clean_val(row.get("施設カテゴリー"))
            genre = clean_val(row.get("大ジャンル・分野"))
            operator = clean_val(row.get("運営区分"))
            operator_group = classify_operator_group(operator)
            summary = clean_val(row.get("ひとこと紹介・主な特色"))
            scale = clean_val(row.get("規模区分"))
            stay_duration = clean_val(row.get("見学時間の目安"))
            fee_band = clean_val(row.get("料金帯タグ"))
            adult_fee = clean_val(row.get("一般料金（常設展）"))
            child_fee = clean_val(row.get("子ども・学生料金"))
            senior_fee = clean_val(row.get("シニア料金・対象年齢"))
            discounts = clean_val(row.get("無料デー・各種割引・パス"))
            reservation = clean_val(row.get("予約区分"))
            station = clean_val(row.get("最寄り駅・アクセス"))
            subjects = split_tags(row.get("関連教科・学びタグ"))
            scene_tags = split_tags(row.get("一般向け利用シーンタグ"))
            companion_tags = [t for t in scene_tags if t in COMPANION_SET]
            style_tags = [t for t in scene_tags if t in STYLE_SET]
            other_scene_tags = [
                t for t in scene_tags if t not in COMPANION_SET and t not in STYLE_SET
            ]
            photo_memo = clean_val(row.get("撮影可否・ルールメモ"))
            photo_policy = extract_photo_policy(photo_memo)
            csv_photo_path = clean_val(row.get("メイン写真パス")) or None
            local_photo_path = resolve_local_photo_path(csv_photo_path, fid, base_dir, area_code)
            media_entry = media_registry.get(fid) or {}
            diag_entry = diagrams_registry.get(fid) or {}

            reg_main = media_entry.get("main") if isinstance(media_entry.get("main"), dict) else None
            reg_gallery = [
                g for g in (media_entry.get("gallery") or []) if isinstance(g, dict) and g.get("src")
            ]

            if local_photo_path:
                main_photo = {
                    "src": local_photo_path,
                    "thumb_src": local_photo_path,
                    "alt": f"{name}の写真",
                    "caption": f"{name}（外観・建築）",
                    "aspect": "外観・建築",
                    "credit": "自作撮影",
                    "rights_status": "self_taken",
                }
                gallery_photos = reg_gallery
                if reg_main and reg_main.get("src"):
                    gallery_photos = [reg_main] + gallery_photos
            elif reg_main and reg_main.get("src"):
                main_photo = reg_main
                gallery_photos = reg_gallery
            else:
                main_photo = None
                gallery_photos = []

            all_photos = ([main_photo] if main_photo else []) + gallery_photos
            photo_count = len(all_photos)
            media_aspects = []
            for p in all_photos:
                asp = p.get("aspect")
                if asp and asp not in media_aspects:
                    media_aspects.append(asp)
            if photo_count:
                media_counts["facilities_with_photos"] += 1
                media_counts["total_photos"] += photo_count

            diagrams = [
                d for d in (diag_entry.get("diagrams") or []) if isinstance(d, dict) and d.get("src")
            ]
            floor_guide = diag_entry.get("floor_guide") if isinstance(diag_entry.get("floor_guide"), dict) else None
            diagram_count = len(diagrams)
            if diagram_count:
                media_counts["facilities_with_diagrams"] += 1
                media_counts["total_diagrams"] += diagram_count

            diagram_keywords: list[str] = list(diag_entry.get("search_keywords") or [])
            if floor_guide:
                for z in floor_guide.get("zones") or []:
                    if isinstance(z, dict):
                        diagram_keywords.extend([str(z.get("name") or ""), str(z.get("detail") or "")])

            thumb_src = None
            thumb_alt = None
            if main_photo:
                thumb_src = main_photo.get("thumb_src") or main_photo.get("src")
                thumb_alt = main_photo.get("alt") or f"{name}の写真"

            cat_memo = clean_val(row.get("カテゴリー固有メモ"))
            official_url = clean_val(row.get("公式サイトURL")) or None
            if official_url and not re.match(r"^https?://", official_url):
                official_url = None
            fee_guide_url = clean_val(row.get("料金案内URL")) or None
            if fee_guide_url and not re.match(r"^https?://", fee_guide_url):
                fee_guide_url = None
            source_urls = split_urls(row.get("一次出典URL"), official_url)
            status = clean_val(row.get("ステータス")) or "一次確認待ち"
            last_verified = clean_val(row.get("最終確認日")) or None
            if last_verified and last_verified > latest_verified:
                latest_verified = last_verified
            fee_badges = extract_fee_badges(row)

            if status == "公開中":
                status_counts["open_count"] += 1
            elif status == "休館・リニューアル中":
                status_counts["renovation_count"] += 1
            else:
                status_counts["pending_count"] += 1

            search_source = " ".join([
                name, kana, pref, municipality, area_group,
                category, genre, operator, summary,
                scale, stay_duration, fee_band,
                adult_fee, child_fee, senior_fee, discounts,
                reservation, station,
                " ".join(subjects), " ".join(scene_tags),
                " ".join(fee_badges), photo_memo, cat_memo,
                " ".join(diagram_keywords),
            ])
            search_text = normalize_for_search(search_source)

            list_item = {
                "no": no_val,
                "global_no": global_no,
                "id": fid,
                "name": name,
                "kana": kana,
                "area_code": area_code,
                "prefecture": pref,
                "municipality": municipality,
                "area_group": area_group,
                "category": category,
                "genre": genre,
                "operator_type": operator,
                "operator_group": operator_group,
                "short_summary": summary,
                "scale_level": scale,
                "stay_duration": stay_duration,
                "fee_band": fee_band or "確認中",
                "reservation_type": reservation,
                "station_access": station,
                "fee_badges": fee_badges,
                "companion_tags": companion_tags,
                "style_tags": style_tags + other_scene_tags,
                "subjects": subjects,
                "thumbnail": thumb_src,
                "thumbnail_alt": thumb_alt,
                "photo_count": photo_count,
                "diagram_count": diagram_count,
                "media_aspects": media_aspects,
                "photo_policy": photo_policy,
                "category_memo": cat_memo,
                "official_url": official_url,
                "status": status,
                "search_text": search_text,
            }
            items_list.append(list_item)

            detail_item = {
                "no": no_val,
                "global_no": global_no,
                "id": fid,
                "basic": {
                    "name": name,
                    "kana": kana,
                    "area": {
                        "region": "関東",
                        "area_code": area_code,
                        "prefecture": pref,
                        "municipality": municipality,
                        "area_group": area_group,
                    },
                    "category": category,
                    "genre": genre,
                    "operator_type": operator,
                    "operator_group": operator_group,
                    "short_summary": summary,
                },
                "access": {
                    "station_access": station,
                    "official_url": official_url,
                    "reservation_type": reservation,
                    "map_search_url": f"https://www.google.com/maps/search/?api=1&query={quote_plus(f'{pref} {name}')}",
                },
                "scale": {
                    "scale_level": scale,
                    "stay_duration": stay_duration,
                },
                "fees": {
                    "fee_band": fee_band or "確認中",
                    "url": fee_guide_url,
                    "common_note": COMMON_FEE_NOTE,
                    "generation": {
                        "adult": adult_fee or "公式サイトにて確認中",
                        "child_student": child_fee or "公式サイトにて確認中",
                        "senior": senior_fee or "公式サイトにて確認中",
                    },
                    "discounts_memo": discounts or "公式サイトにて確認中",
                    "badges": fee_badges,
                },
                "features": {
                    "highlights_summary": summary,
                    "category_memo": cat_memo or None,
                },
                "education": {
                    "subjects": subjects,
                },
                "general_tags": {
                    "companion": companion_tags,
                    "style": style_tags + other_scene_tags,
                },
                "photos": {
                    "main": main_photo,
                    "gallery": gallery_photos,
                },
                "diagrams": diagrams,
                "floor_guide": floor_guide,
                "photo_rules": {
                    "policy": photo_policy,
                    "memo": photo_memo or "館内の撮影可否・三脚利用等の規定は現地案内・公式サイトをご確認ください。",
                },
                "category_details": build_category_details(category, cat_memo),
                "management": {
                    "status": status,
                    "source_urls": source_urls,
                    "last_verified": last_verified,
                },
            }
            items_detail_map[fid] = detail_item

            category_counts[category] = category_counts.get(category, 0) + 1
            area_group_counts[area_group] = area_group_counts.get(area_group, 0) + 1

    if not items_list:
        raise ValueError(f"有効な施設レコードが見つかりませんでした: {csv_path}")

    return (
        items_list,
        items_detail_map,
        category_counts,
        area_group_counts,
        status_counts,
        media_counts,
        latest_verified,
    )


def _write_area_files(
    area_dir: Path,
    area_code: str,
    area_name: str,
    stamp: str,
    items_list: list[dict],
    items_detail_map: dict[str, dict],
    status_counts: dict[str, int],
    media_counts: dict[str, int],
) -> dict:
    items_dir = area_dir / "items"
    items_dir.mkdir(parents=True, exist_ok=True)

    list_data = {
        "updated_at": stamp,
        "area_code": area_code,
        "area_name": area_name,
        "total_count": len(items_list),
        "verification_summary": status_counts,
        "media_summary": media_counts,
        "items": items_list,
    }
    (area_dir / "list.json").write_text(
        json.dumps(list_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    for stale in items_dir.glob("*.json"):
        if stale.stem not in items_detail_map:
            stale.unlink()
    for fid, detail in items_detail_map.items():
        (items_dir / f"{fid}.json").write_text(
            json.dumps(detail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return list_data


def convert_csv(
    csv_path: Path,
    base_dir: Path,
    updated_at: str | None = None,
    area_code: str = "tokyo",
    area_name: str = "東京都",
) -> dict:
    """単一CSV互換変換（既存テストおよび単県手動変換用）。"""
    data_dir = base_dir / "data"
    area_dir = data_dir / "areas" / area_code
    (
        items_list,
        items_detail_map,
        category_counts,
        area_group_counts,
        status_counts,
        media_counts,
        latest_verified,
    ) = _build_area_records(csv_path, base_dir, area_code, area_name, global_no_start=1)

    stamp = updated_at or latest_verified or date.today().isoformat()
    list_data = _write_area_files(
        area_dir,
        area_code,
        area_name,
        stamp,
        items_list,
        items_detail_map,
        status_counts,
        media_counts,
    )

    index_data = {
        "updated_at": stamp,
        "total_count": len(items_list),
        "verification_summary": status_counts,
        "media_summary": media_counts,
        "categories": [
            {"name": cat, "count": category_counts.get(cat, 0)}
            for cat in CATEGORY_ORDER
        ],
        "areas": [
            {
                "code": area_code,
                "name": area_name,
                "region": "関東",
                "count": len(items_list),
                "sub_areas": area_group_counts,
                "verification_summary": status_counts,
                "media_summary": media_counts,
                "list_path": f"data/areas/{area_code}/list.json",
            }
        ],
    }
    (data_dir / "index.json").write_text(
        json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    bundle_payload = {
        "index": index_data,
        "list": list_data,
        "details": items_detail_map,
    }
    bundle_js = (
        "// Auto-generated local fallback bundle for file:// preview\n"
        "window.BANTAI_MUSEUM_DB_BUNDLE = "
        + json.dumps(bundle_payload, ensure_ascii=False)
        + ";\n"
    )
    (area_dir / "bundle.js").write_text(bundle_js, encoding="utf-8")

    print(f"変換完了 ({area_name}): {len(items_list)}施設を出力しました。")
    return index_data


def convert_all_areas(base_dir: Path, updated_at: str | None = None) -> dict:
    """首都圏4都県のCSVをまとめて変換し、統合インデックスとバンドルを出力する。"""
    source_dir = base_dir / "data" / "source"
    data_dir = base_dir / "data"

    total_cats = {c: 0 for c in CATEGORY_ORDER}
    total_status = {"open_count": 0, "renovation_count": 0, "pending_count": 0}
    total_media = {
        "facilities_with_photos": 0,
        "total_photos": 0,
        "facilities_with_diagrams": 0,
        "total_diagrams": 0,
    }
    all_items: list[dict] = []
    all_details: dict[str, dict] = {}
    areas_meta: list[dict] = []
    area_lists_for_bundle: dict[str, dict] = {}
    latest_verified = ""
    tokyo_bundle_list = None
    tokyo_bundle_details = None

    # First pass builds records so global updated_at stamp is consistent across all files
    built = []
    global_no = 1
    for area_code, area_name, csv_name in AREA_DEFINITIONS:
        csv_path = source_dir / csv_name
        if not csv_path.is_file():
            raise FileNotFoundError(f"必須CSVが見つかりません: {csv_path}")
        res = _build_area_records(csv_path, base_dir, area_code, area_name, global_no_start=global_no)
        built.append((area_code, area_name, res))
        global_no += len(res[0])
        if res[6] and res[6] > latest_verified:
            latest_verified = res[6]

    stamp = updated_at or latest_verified or date.today().isoformat()

    for area_code, area_name, res in built:
        items_list, items_detail_map, cat_counts, area_group_counts, status_counts, media_counts, _ = res
        area_dir = data_dir / "areas" / area_code
        list_data = _write_area_files(
            area_dir,
            area_code,
            area_name,
            stamp,
            items_list,
            items_detail_map,
            status_counts,
            media_counts,
        )
        area_lists_for_bundle[area_code] = list_data
        all_items.extend(items_list)
        all_details.update(items_detail_map)

        for c, n in cat_counts.items():
            total_cats[c] = total_cats.get(c, 0) + n
        for k, n in status_counts.items():
            total_status[k] = total_status.get(k, 0) + n
        for k, n in media_counts.items():
            total_media[k] = total_media.get(k, 0) + n

        areas_meta.append({
            "code": area_code,
            "name": area_name,
            "region": "関東",
            "count": len(items_list),
            "sub_areas": area_group_counts,
            "verification_summary": status_counts,
            "media_summary": media_counts,
            "list_path": f"data/areas/{area_code}/list.json",
        })

        if area_code == "tokyo":
            tokyo_bundle_list = list_data
            tokyo_bundle_details = items_detail_map

        print(
            f"  [{area_code}] {area_name}: {len(items_list)}施設 | "
            f"公開中 {status_counts['open_count']} / 休館 {status_counts['renovation_count']} / 確認待ち {status_counts['pending_count']} | "
            f"写真 {media_counts['facilities_with_photos']}施設({media_counts['total_photos']}枚) / "
            f"構成図 {media_counts['facilities_with_diagrams']}施設"
        )

    index_data = {
        "updated_at": stamp,
        "total_count": len(all_items),
        "verification_summary": total_status,
        "media_summary": total_media,
        "categories": [
            {"name": cat, "count": total_cats.get(cat, 0)}
            for cat in CATEGORY_ORDER
        ],
        "areas": areas_meta,
    }
    (data_dir / "index.json").write_text(
        json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 関東1都6県統合バンドル（file://ローカル動作確認フォールバック用）
    combined_list = {
        "updated_at": stamp,
        "area_code": "all",
        "area_name": "関東1都6県",
        "total_count": len(all_items),
        "verification_summary": total_status,
        "media_summary": total_media,
        "items": all_items,
    }
    combined_bundle = {
        "index": index_data,
        "list": combined_list,
        "areas": area_lists_for_bundle,
        "details": all_details,
    }
    (data_dir / "bundle.js").write_text(
        "// Auto-generated local fallback bundle for file:// preview (all Kanto areas)\n"
        "window.BANTAI_MUSEUM_DB_BUNDLE = "
        + json.dumps(combined_bundle, ensure_ascii=False)
        + ";\n",
        encoding="utf-8",
    )

    # 後方互換: data/areas/tokyo/bundle.js も最新状態へ同期
    if tokyo_bundle_list is not None and tokyo_bundle_details is not None:
        tokyo_bundle = {
            "index": index_data,
            "list": tokyo_bundle_list,
            "details": tokyo_bundle_details,
        }
        (data_dir / "areas" / "tokyo" / "bundle.js").write_text(
            "// Auto-generated local fallback bundle for file:// preview (Tokyo)\n"
            "window.BANTAI_MUSEUM_DB_BUNDLE = "
            + json.dumps(tokyo_bundle, ensure_ascii=False)
            + ";\n",
            encoding="utf-8",
        )

    print(f"\n変換完了（関東1都6県合計）: {len(all_items)}施設を出力しました。")
    print(
        f"  一次確認状況: 公開中 {total_status['open_count']} / "
        f"休館・リニューアル中 {total_status['renovation_count']} / "
        f"一次確認待ち {total_status['pending_count']}"
    )
    print(
        f"  メディア状況: 写真あり {total_media['facilities_with_photos']}施設 ({total_media['total_photos']}枚) / "
        f"構成図あり {total_media['facilities_with_diagrams']}施設 ({total_media['total_diagrams']}点)"
    )
    print(f"  - {data_dir / 'index.json'}")
    print(f"  - {data_dir / 'bundle.js'}")
    return index_data


def main() -> int:
    base = Path(__file__).resolve().parent.parent
    args = sys.argv[1:]
    if args:
        convert_csv(Path(args[0]), base)
    else:
        convert_all_areas(base)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
