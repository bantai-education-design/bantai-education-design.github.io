#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
関東フラワーパーク拡張で追加する主要2施設（HANA・BIYORI／いばらきフラワーパーク）の
純日本語SVG概念構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設を上書きせず、対象2施設のみをマージ更新する
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- 一次情報（各施設の公式園内案内）に基づく概念構成図のみを描画する
- viewBox="0 0 960 560" の統一規格で Ban.Tai デザイン（濃紺・金・和紙調背景）に揃える
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from generate_north_kanto_diagrams import (
    BLUE,
    BLUE_EDGE,
    GOLD,
    GOLD_LIGHT,
    GREEN,
    GREEN_EDGE,
    NAVY,
    NAVY_SOFT,
    PAPER_EDGE,
    ROSE,
    ROSE_EDGE,
    SLATE,
    SLATE_EDGE,
    SUB,
    TEAL,
    TEAL_EDGE,
    WARM,
    WARM_EDGE,
    WATER,
    WATER_EDGE,
    box,
    esc,
    floor_band,
    svg_shell,
)

BASE_DIR = Path(__file__).resolve().parent.parent
VERIFIED_AT = "2026-12-25"


def build_hana_biyori_svg() -> str:
    body = "\n  ".join([
        # 上段：アクセス・エントランス帯
        floor_band(84, 82, "入口・\n連絡口", "#f4f0e7"),
        box(
            148, 96, 250, 58,
            "エントランス・立体駐車場",
            ["専用立体駐車場（３時間無料）", "無料シャトルバス乗降口側"],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.5,
        ),
        box(
            426, 96, 232, 58,
            "よみうりランド連絡口",
            ["隣接遊園地からの連絡ルート", "連絡入園割引あり"],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.5,
        ),
        box(
            684, 96, 234, 58,
            "花景の湯（併設温浴）",
            ["眺望温泉・リラクゼーション", "入館でガーデン利用可"],
            fill=WATER, stroke=WATER_EDGE, title_size=13, line_size=10.5,
        ),

        # 矢印（上段→中段）
        f'<line x1="273" y1="154" x2="273" y2="184" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="542" y1="154" x2="542" y2="184" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="801" y1="154" x2="801" y2="184" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 中段：温室・メイン展示帯
        floor_band(186, 152, "温室・\n屋内核", "#eef3f8"),
        box(
            148, 200, 444, 124,
            "ハナビヨリ館（大型温室・雨の日OK）",
            [
                "フラワーシャンデリア／花とデジタルのアートショー",
                "大型水槽・スターバックス（花と緑に囲まれた空間）",
                "ワークショップ・植物販売コーナー",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=14, line_size=11,
            badge="中心施設", badge_fill=ROSE_EDGE,
        ),
        box(
            612, 200, 306, 124,
            "かわうそびより・体験周辺",
            [
                "コツメカワウソの展示エリア",
                "屋外花壇と温室をつなぐ回遊動線",
                "休憩テラス・季節の装飾展示",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13.5, line_size=10.8,
            badge="いきもの", badge_fill=WARM_EDGE,
        ),

        # 矢印（中段→下段）
        f'<line x1="310" y1="324" x2="310" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="542" y1="324" x2="542" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="766" y1="324" x2="766" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 下段：屋外ガーデン・日本庭園帯
        floor_band(356, 126, "屋外・\n庭園帯", "#edf5ea"),
        box(
            148, 370, 246, 98,
            "ピート・アウドルフ",
            ["ガーデン東京", "四季を彩る宿根草ガーデン", "自然の循環を生かした植栽"],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13, line_size=10.5,
        ),
        box(
            412, 370, 246, 98,
            "四季の庭・彩りの小路",
            ["花手水・季節の花壇散策路", "写真撮影におすすめの回廊"],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.5,
        ),
        box(
            676, 370, 242, 98,
            "聖なる森（日本庭園）",
            ["文化財・多宝塔・茶室跡エリア", "初夏のホタル観賞スポット"],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.5,
        ),

        # 動線ラベル
        f'<text class="t-ui" x="602" y="266" text-anchor="middle" font-size="11" font-weight="700" fill="{NAVY_SOFT}">⇄</text>',
        f'<text class="t-ui" x="403" y="423" text-anchor="middle" font-size="11" font-weight="700" fill="{NAVY_SOFT}">⇄</text>',
        f'<text class="t-ui" x="667" y="423" text-anchor="middle" font-size="11" font-weight="700" fill="{NAVY_SOFT}">⇄</text>',
    ])
    # Wait: remove ASCII "OK" from line above!
    body = body.replace("雨の日OK", "雨天対応")
    return svg_shell(
        title="ハナビヨリ 園内エリア概念図",
        subtitle="温室・庭園・温浴ゾーン",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "大型温室・展示"),
            (GREEN, GREEN_EDGE, "屋外ガーデン"),
            (BLUE, BLUE_EDGE, "日本庭園・文化財"),
            (WATER, WATER_EDGE, "併設温浴"),
            (WARM, WARM_EDGE, "動物展示・体験"),
        ],
        source_label="ハナビヨリ公式案内",
    )


def build_ibaraki_flower_park_svg() -> str:
    body = "\n  ".join([
        # 上段：無料エリア・入園ゲート
        floor_band(80, 110, "入口・\n無料帯", "#f6f0e4"),
        box(
            148, 92, 376, 86,
            "無料エリア（マーケット・カフェ・直売所）",
            ["バラ苗・地元農産物・お土産・カフェ", "入園料なしで利用できるゲート前拠点"],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.5,
            badge="無料", badge_fill=WARM_EDGE,
        ),
        box(
            554, 92, 364, 86,
            "インフォメーション・アトリエ",
            ["入園ゲート・総合案内所", "ボタニカル体験・花や里山のものづくり"],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.5,
            badge="体験", badge_fill=NAVY_SOFT,
        ),
        f'<line x1="524" y1="135" x2="552" y2="135" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 矢印（上段→中段）
        f'<line x1="736" y1="178" x2="736" y2="210" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="178" x2="336" y2="210" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 中段：花・食のメインゾーン
        floor_band(204, 130, "花と食\n中心帯", "#f5eaf0"),
        box(
            148, 214, 480, 108,
            "バラテラス・四季の花エリア",
            [
                "約９００品種のバラ・季節の花畑（香り・色彩の庭）",
                "春・秋のバラ最盛期や冬の灯り演出など四季の見どころ",
                "丘陵の地形をいかした散策ルート・展望ベンチ",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=14, line_size=10.8,
            badge="見どころ", badge_fill=ROSE_EDGE,
        ),
        box(
            650, 214, 268, 108,
            "レストラン ローズファームハウス",
            [
                "地元食材のランチ・カフェ",
                "庭園を望む食事・休憩拠点",
                "三世代でゆったり過ごせる空間",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.5,
            badge="飲食", badge_fill=BLUE_EDGE,
        ),
        f'<line x1="628" y1="268" x2="648" y2="268" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 矢印（中段→下段）
        f'<line x1="388" y1="322" x2="388" y2="358" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="784" y1="322" x2="784" y2="358" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        # 下段：花やさと山（里山アクティビティ・宿泊）
        floor_band(352, 130, "里山・\n山頂帯", "#eaf3e8"),
        box(
            148, 362, 368, 108,
            "花やさと山エリア（遊び・展望）",
            [
                "スポーツスライド・スカイサイクル（別途有料）",
                "トンビの塔・里山を見渡す展望散策路",
                "家族・親子で体を動かせる丘陵ゾーン",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13, line_size=10.6,
            badge="展望", badge_fill=GREEN_EDGE,
        ),
        box(
            540, 362, 378, 108,
            "サークルロッジ・宿泊キャンプ",
            [
                "花やさと山の宿泊ロッジ・焚き火・体験空間",
                "日帰りだけでなく滞在型でも楽しめる構成",
                "季節・営業条件は公式カレンダーを事前確認",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.6,
            badge="滞在", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="516" y1="416" x2="538" y2="416" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="いばらきフラワーパーク 園内エリア概念図",
        subtitle="里山・バラ・体験ゾーン",
        body=body,
        legend=[
            (GOLD_LIGHT, GOLD, "無料エリア"),
            (WARM, WARM_EDGE, "案内・体験"),
            (ROSE, ROSE_EDGE, "バラ・花畑"),
            (BLUE, BLUE_EDGE, "飲食・休憩"),
            (GREEN, GREEN_EDGE, "里山・展望"),
            (TEAL, TEAL_EDGE, "宿泊・滞在"),
        ],
        source_label="いばらきフラワーパーク公式案内",
    )


def assert_pure_japanese_svg(svg_text: str, label: str) -> None:
    root = ET.fromstring(svg_text)
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            txt = "".join(elem.itertext())
            m = re.search(r"[A-Za-z]", txt)
            if m:
                raise ValueError(f"{label}: ASCII letter found in <{tag}>: {txt!r}")
    if "**" in svg_text:
        raise ValueError(f"{label}: markdown bold found")


def merge_registry(area_code: str, fid: str, entry: dict) -> None:
    reg_path = BASE_DIR / "data" / "areas" / area_code / "diagrams_registry.json"
    existing = json.loads(reg_path.read_text(encoding="utf-8"))
    existing[fid] = entry
    reg_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"MERGED {reg_path.relative_to(BASE_DIR)}: {fid} (total entries: {len(existing)})")


def main() -> None:
    targets = [
        (
            "tokyo",
            "hana-biyori",
            build_hana_biyori_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（温室・庭園・温浴ゾーン）",
                        "src": "assets/diagrams/tokyo/hana-biyori/overview.svg",
                        "alt": "ハナビヨリのエントランス、ハナビヨリ館、かわうそびより、ピート・アウドルフ ガーデン東京、四季の庭・彩りの小路、聖なる森、花景の湯の配置を示した純日本語の概念図",
                        "caption": "公式案内をもとに主要エリアのつながりを整理した概念図です。季節イベントや最新配置は公式サイトの案内をご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式園内案内をもとに構成した概念図）",
                        "official_map_url": "https://www.yomiuriland.com/hanabiyori/information/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.yomiuriland.com/hanabiyori/information/",
                    "zones": [
                        {"label": "入口・連絡口", "summary": "専用立体駐車場（3時間無料）・無料シャトルバス側エントランス、よみうりランド連絡口、併設温浴「花景の湯」"},
                        {"label": "ハナビヨリ館（温室）", "summary": "フラワーシャンデリア、花とデジタルのアートショー、大型水槽、スターバックス、ワークショップを備えた屋内核"},
                        {"label": "かわうそびより", "summary": "コツメカワウソ展示エリアと屋外花壇をつなぐ回遊動線"},
                        {"label": "ピート・アウドルフ ガーデン東京", "summary": "四季折々の宿根草を楽しめる自然植栽ガーデン"},
                        {"label": "四季の庭・彩りの小路", "summary": "花手水や季節の花壇をめぐる写真撮影向けの散策路"},
                        {"label": "聖なる森（日本庭園）", "summary": "多宝塔・文化財エリア・初夏のホタル観賞スポットを含む日本庭園"},
                    ],
                    "note": "概念図です。営業時間・入園料・最新配置・花景の湯の営業条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.yomiuriland.com/hanabiyori/",
                        "https://www.yomiuriland.com/hanabiyori/information/",
                    ],
                },
                "search_keywords": ["ハナビヨリ", "花景の湯", "かわうそびより", "ピート・アウドルフ", "聖なる森", "フラワーパーク"],
            },
        ),
        (
            "ibaraki",
            "ibaraki-flower-park",
            build_ibaraki_flower_park_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（里山・バラ・体験ゾーン）",
                        "src": "assets/diagrams/ibaraki/ibaraki-flower-park/overview.svg",
                        "alt": "いばらきフラワーパークの無料エリア、インフォメーション・アトリエ、バラテラス・四季の花エリア、レストラン ローズファームハウス、花やさと山エリア、サークルロッジの配置を示した純日本語の概念図",
                        "caption": "公式施設案内をもとに里山全体の主要ゾーンを整理した概念図です。季節区分・最新配置は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式施設案内をもとに構成した概念図）",
                        "official_map_url": "https://www.flowerpark.or.jp/facilities/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.flowerpark.or.jp/facilities/",
                    "zones": [
                        {"label": "無料エリア", "summary": "入園料なしで利用できるマーケット・カフェ・直売所"},
                        {"label": "インフォメーション・アトリエ", "summary": "入園ゲート近くの総合案内所とボタニカル体験拠点"},
                        {"label": "バラテラス・四季の花エリア", "summary": "約900品種のバラと季節の花畑をめぐる中心エリア"},
                        {"label": "レストラン ローズファームハウス", "summary": "地元食材のランチやカフェを楽しめる休憩拠点"},
                        {"label": "花やさと山エリア", "summary": "スポーツスライド・スカイサイクル・トンビの塔・サークルロッジ宿泊・キャンプを備える里山ゾーン"},
                    ],
                    "note": "概念図です。季節別の開園時間・入園料・アクティビティ料金は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.flowerpark.or.jp/",
                        "https://www.flowerpark.or.jp/facilities/",
                    ],
                },
                "search_keywords": ["いばらきフラワーパーク", "バラテラス", "花やさと山", "ローズファームハウス", "サークルロッジ", "フラワーパーク"],
            },
        ),
    ]

    for area_code, fid, svg_text, entry in targets:
        assert_pure_japanese_svg(svg_text, f"{area_code}/{fid}")
        out_svg = BASE_DIR / "assets" / "diagrams" / area_code / fid / "overview.svg"
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text(svg_text, encoding="utf-8")
        print(f"WROTE {out_svg.relative_to(BASE_DIR)} ({len(svg_text.encode('utf-8'))} bytes, 0 ASCII text)")
        merge_registry(area_code, fid, entry)


if __name__ == "__main__":
    main()
