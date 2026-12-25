#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Googleスプレッドシート（CSV書き出し）から公式HP用3層JSONデータを自動生成するスクリプト
Ban.Tai Education Design - 東京 博物館・美術館・動物園・庭園・工場見学 総合データベース

27列形式（管理シート標準）および29列形式（末尾に「料金案内URL」「一次出典URL」を追加）の両方に対応します。

使い方:
  python3 tools/museum-database/scripts/csv_to_json.py [input.csv]
  （引数を省略すると data/source/tokyo_100_master.csv を優先探索します）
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

WARDS_23 = {
    "千代田区", "中央区", "港区", "新宿区", "文京区", "台東区", "墨田区", "江東区",
    "品川区", "目黒区", "大田区", "世田谷区", "渋谷区", "中野区", "杉並区", "豊島区",
    "北区", "荒川区", "板橋区", "練馬区", "足立区", "葛飾区", "江戸川区",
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
    "みどりの日",
    "敬老の日",
    "国際博物館の日",
    "文化の日",
    "こどもの日",
    "無料開園日",
    "無料観覧日",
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


def classify_area_group(municipality: str) -> str:
    if not municipality:
        return "その他"
    parts = re.split(r"[・/／、,]", municipality)
    if any(p.strip() in WARDS_23 for p in parts):
        return "東京23区"
    return "多摩地域"


def classify_operator_group(operator: str) -> str:
    if operator in ("国立", "国営"):
        return "国立・国営"
    if operator == "都立":
        return "都立"
    if operator in ("区立", "市立", "公立"):
        return "区市立・公立"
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


def load_media_registry(tokyo_dir: Path) -> dict[str, dict]:
    reg_path = tokyo_dir / "media_registry.json"
    if not reg_path.is_file():
        return {}
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    facs = data.get("facilities")
    return facs if isinstance(facs, dict) else {}


def load_diagrams_registry(tokyo_dir: Path) -> dict[str, dict]:
    reg_path = tokyo_dir / "diagrams_registry.json"
    if not reg_path.is_file():
        return {}
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def resolve_local_photo_path(csv_photo_path: str | None, fid: str, base_dir: Path) -> str | None:
    if csv_photo_path and (base_dir / csv_photo_path).is_file():
        return csv_photo_path
    default_webp = f"assets/images/tokyo/{fid}/main.webp"
    if (base_dir / default_webp).is_file():
        return default_webp
    return None


def convert_csv(csv_path: Path, base_dir: Path, updated_at: str | None = None) -> dict:
    data_dir = base_dir / "data"
    tokyo_dir = data_dir / "areas" / "tokyo"
    media_registry = load_media_registry(tokyo_dir)
    diagrams_registry = load_diagrams_registry(tokyo_dir)

    items_list: list[dict] = []
    items_detail_map: dict[str, dict] = {}
    category_counts = {c: 0 for c in CATEGORY_ORDER}
    area_group_counts = {"東京23区": 0, "多摩地域": 0}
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
            kana = clean_val(row.get("よみ"))
            pref = clean_val(row.get("都道府県")) or "東京都"
            municipality = clean_val(row.get("市区町村"))
            area_group = classify_area_group(municipality)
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
            local_photo_path = resolve_local_photo_path(csv_photo_path, fid, base_dir)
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
                "id": fid,
                "name": name,
                "kana": kana,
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
                "id": fid,
                "basic": {
                    "name": name,
                    "kana": kana,
                    "area": {
                        "region": "関東",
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
            if area_group in area_group_counts:
                area_group_counts[area_group] += 1

    if not items_list:
        raise ValueError(f"有効な施設レコードが見つかりませんでした: {csv_path}")

    stamp = updated_at or latest_verified or date.today().isoformat()
    items_dir = tokyo_dir / "items"
    items_dir.mkdir(parents=True, exist_ok=True)

    # 1. data/index.json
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
                "code": "tokyo",
                "name": "東京都",
                "region": "関東",
                "count": len(items_list),
                "sub_areas": area_group_counts,
                "list_path": "data/areas/tokyo/list.json",
            }
        ],
    }
    (data_dir / "index.json").write_text(
        json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 2. data/areas/tokyo/list.json
    list_data = {
        "updated_at": stamp,
        "area_code": "tokyo",
        "area_name": "東京都",
        "total_count": len(items_list),
        "verification_summary": status_counts,
        "media_summary": media_counts,
        "items": items_list,
    }
    (tokyo_dir / "list.json").write_text(
        json.dumps(list_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 3. data/areas/tokyo/items/{id}.json
    for stale in items_dir.glob("*.json"):
        if stale.stem not in items_detail_map:
            stale.unlink()
    for fid, detail in items_detail_map.items():
        (items_dir / f"{fid}.json").write_text(
            json.dumps(detail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    # 4. data/areas/tokyo/bundle.js（file://ローカル動作確認フォールバック用）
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
    (tokyo_dir / "bundle.js").write_text(bundle_js, encoding="utf-8")

    print(f"変換完了: {len(items_list)}施設を出力しました。")
    print(
        f"  一次確認状況: 公開中 {status_counts['open_count']} / "
        f"休館・リニューアル中 {status_counts['renovation_count']} / "
        f"一次確認待ち {status_counts['pending_count']}"
    )
    print(
        f"  メディア状況: 写真あり {media_counts['facilities_with_photos']}施設 ({media_counts['total_photos']}枚) / "
        f"構成図あり {media_counts['facilities_with_diagrams']}施設 ({media_counts['total_diagrams']}点)"
    )
    print(f"  - {data_dir / 'index.json'}")
    print(f"  - {tokyo_dir / 'list.json'}")
    print(f"  - {items_dir}/*.json ({len(items_detail_map)}件)")
    print(f"  - {tokyo_dir / 'bundle.js'}")
    return index_data


def main() -> int:
    base = Path(__file__).resolve().parent.parent
    args = sys.argv[1:]
    if args:
        csv_file = Path(args[0])
    else:
        default_source = base / "data" / "source" / "tokyo_100_master.csv"
        if default_source.is_file():
            csv_file = default_source
        else:
            candidates = list(Path(".").glob("*.csv")) + list(base.glob("*.csv"))
            if not candidates:
                print(
                    "エラー: CSVファイルを指定してください。"
                    "例: python3 tools/museum-database/scripts/csv_to_json.py "
                    "tools/museum-database/data/source/tokyo_100_master.csv"
                )
                return 1
            csv_file = candidates[0]
    convert_csv(csv_file, base)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
