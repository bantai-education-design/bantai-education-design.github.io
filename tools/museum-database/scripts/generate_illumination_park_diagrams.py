#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
関東イルミネーションパーク拡張のうち、Wikimedia Commons上で権利確認済み写真が
0枚の4施設（さがみ湖MORI MORI／かわち水と緑のふれあい公園／霞ヶ浦総合公園／
若竹の杜 若山農場）の純日本語SVG概念構成図を生成し、各都県の
diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設を上書きせず、対象4施設のみをマージ更新する
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- 一次情報（各施設・自治体の公式園内案内）に基づく概念構成図のみを描画する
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
    NAVY_SOFT,
    ROSE,
    ROSE_EDGE,
    SLATE,
    SLATE_EDGE,
    TEAL,
    TEAL_EDGE,
    WARM,
    WARM_EDGE,
    WATER,
    WATER_EDGE,
    box,
    floor_band,
    svg_shell,
)

BASE_DIR = Path(__file__).resolve().parent.parent
VERIFIED_AT = "2026-12-26"


def build_sagamiko_svg() -> str:
    body = "\n  ".join([
        # 上段：山頂エリア帯
        floor_band(82, 114, "山頂・\n展望帯", "#eef3f8"),
        box(
            148, 94, 372, 90,
            "山頂エリア（お山のかんらんしゃ・森）",
            [
                "光の森・光の空中アスレチック・展望スポット",
                "観覧車から関東最大級約６００万球の全景を一望",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.5,
            badge="山頂", badge_fill=BLUE_EDGE,
        ),
        box(
            544, 94, 374, 90,
            "虹のリフト（山麓〜山頂連絡）",
            [
                "斜面の光の虹の上を渡る体験型リフト",
                "１６時以降は無料で乗車可（公式営業案内に準拠）",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.5,
            badge="連絡", badge_fill=ROSE_EDGE,
        ),

        # 中段：山麓イルミリオン中心帯
        floor_band(212, 146, "山麓・\n光中心帯", "#f6eff4"),
        box(
            148, 224, 300, 122,
            "光の花畑・光の海・大トンネル",
            [
                "斜面に広がる光の海と光の花畑",
                "オトイルミ会場（毎時００／１５／",
                "３０／４５分に音楽連動ショー上演）",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.8, line_size=10.4,
            badge="中心", badge_fill=ROSE_EDGE,
        ),
        box(
            468, 224, 224, 122,
            "パディントン タウン",
            [
                "家族・親子向けの体験空間",
                "光の汽車やミニコースター",
                "夜の遊園地アトラクション",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
            badge="家族", badge_fill=WARM_EDGE,
        ),
        box(
            712, 224, 206, 122,
            "光の架け橋・散策路",
            [
                "ウェルカム広場から各所へ",
                "結ぶ回遊ルート・撮影拠点",
                "キッチンカー・飲食売店",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.5, line_size=10.2,
            badge="回遊", badge_fill=TEAL_EDGE,
        ),

        # 下段：入口・併設リゾート帯
        floor_band(374, 108, "入口・\n併設帯", "#f4f0e7"),
        box(
            148, 386, 250, 84,
            "正面ゲート・ウェルカム広場",
            [
                "路線バス乗降口・駐車場連絡",
                "遊園地側とキャンプ側の分岐点",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            418, 386, 240, 84,
            "キャンプ・屋外炊事エリア",
            [
                "ワイルドクッキングガーデン",
                "宿泊キャンプ・日帰り食事拠点",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            678, 386, 240, 84,
            "相模湖温泉 うるり（併設）",
            [
                "園内に隣接する日帰り温浴施設",
                "夜の観賞前後の休憩に便利",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.6, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="273" y1="386" x2="273" y2="348" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="815" y1="386" x2="815" y2="348" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="448" y1="285" x2="466" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="692" y1="285" x2="710" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="224" x2="731" y2="186" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="544" y1="139" x2="522" y2="139" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="さがみ湖モリモリ 園内エリア概念図",
        subtitle="山麓・山頂・温泉ゾーン",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "イルミ中心・リフト"),
            (BLUE, BLUE_EDGE, "山頂展望"),
            (WARM, WARM_EDGE, "家族アトラクション"),
            (TEAL, TEAL_EDGE, "回遊・飲食"),
            (GREEN, GREEN_EDGE, "キャンプ・屋外"),
            (WATER, WATER_EDGE, "併設温浴"),
        ],
        source_label="さがみ湖モリモリ公式案内",
    )


def build_kawachi_fureai_svg() -> str:
    body = "\n  ".join([
        # 上段：水辺・外周イルミネーション帯
        floor_band(84, 134, "水辺・\n外周帯", "#eef4f9"),
        box(
            148, 96, 420, 108,
            "不動免沼（中央の水面・リフレクション）",
            [
                "沼をぐるりと囲む約５０万球のイルミネーション",
                "静かな水面に映り込む光の景色が最大の見どころ",
                "春には公園周囲の八重桜も楽しめる水と緑の空間",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=13.5, line_size=10.6,
            badge="中心景観", badge_fill=WATER_EDGE,
        ),
        box(
            592, 96, 326, 108,
            "外周散策路・撮影エリア",
            [
                "入園無料で一周できるフラットな散策路",
                "家族・三世代・シニア世代も歩きやすい構成",
                "夜は冷え込むため防寒対策を推奨",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.2, line_size=10.6,
            badge="回遊", badge_fill=ROSE_EDGE,
        ),

        # 中段：イベント・光の演出帯
        floor_band(236, 118, "光演出・\n広場帯", "#f7f1e6"),
        box(
            148, 248, 372, 94,
            "かわちイルミネーション展示エリア",
            [
                "開催目安：２０２６年１１月３日〜２０２７年２月１４日",
                "点灯時間：１７時３０分〜２１時３０分（荒天時等注意）",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.4,
            badge="季節開催", badge_fill=WARM_EDGE,
        ),
        box(
            544, 248, 374, 94,
            "クリスマス特別催事・予約企画",
            [
                "１２月１９日の特別開催日は駐車場運用を変更",
                "こたつ企画等の事前予約条件は町公式案内を確認",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.4,
            badge="催事", badge_fill=NAVY_SOFT,
        ),

        # 下段：駐車場・交通マナー帯
        floor_band(372, 110, "駐車・\n案内帯", "#f2f4f1"),
        box(
            148, 384, 372, 86,
            "会場駐車場（点灯期間は原則有料）",
            [
                "町外利用者：月〜木３００円／金〜日祝５００円",
                "町内利用者は役場発行の無料券持参で無料",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.3,
        ),
        box(
            544, 384, 374, 86,
            "来場時の注意・アクセス案内",
            [
                "防犯カメラで車両管理（未払い出庫・路上駐車厳禁）",
                "近隣店舗・施設への無断駐車を避け公式案内へ",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="334" y1="384" x2="334" y2="344" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="248" x2="334" y2="206" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="248" x2="731" y2="206" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="568" y1="150" x2="590" y2="150" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="かわち水と緑のふれあい公園 概念構成図",
        subtitle="不動免沼と光の回遊路",
        body=body,
        legend=[
            (WATER, WATER_EDGE, "不動免沼（水面）"),
            (ROSE, ROSE_EDGE, "外周散策・撮影"),
            (GOLD_LIGHT, GOLD, "イルミ展示"),
            (WARM, WARM_EDGE, "特別催事"),
            (SLATE, SLATE_EDGE, "駐車場（有料）"),
            (GREEN, GREEN_EDGE, "利用マナー・緑地"),
        ],
        source_label="河内町公式案内",
    )


def build_kasumigaura_sogo_svg() -> str:
    body = "\n  ".join([
        # 上段：湖岸・シンボル風車帯
        floor_band(82, 134, "湖岸・\n風車帯", "#eef4f9"),
        box(
            148, 94, 344, 108,
            "オランダ型風車（高さ２５メートル）",
            [
                "羽直径２０メートルの公園シンボル・３６０度展望",
                "水郷桜イルミ（約１９万球）のライトアップ中心",
                "２０２６年１１月２１日〜２０２７年１月１１日点灯",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.3,
            badge="中心", badge_fill=ROSE_EDGE,
        ),
        box(
            512, 94, 210, 108,
            "ネイチャーセンター",
            [
                "霞ヶ浦の魚類・淡水魚",
                "２階に野鳥観察コーナー",
                "春は風車前に花壇展開",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.3,
            badge="学び", badge_fill=TEAL_EDGE,
        ),
        box(
            742, 94, 176, 108,
            "水生植物園・花蓮園",
            [
                "湖岸沿いのアシ原群生",
                "アサザ等の水生植物",
                "四季の自然観察エリア",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.2, line_size=10.1,
            badge="自然", badge_fill=GREEN_EDGE,
        ),

        # 中段：広場・飲食・温浴帯
        floor_band(234, 120, "広場・\n憩い帯", "#f5f1e8"),
        box(
            148, 246, 260, 94,
            "多目的広場・お祭り広場",
            [
                "公園中央の広い芝生・運動空間",
                "地域イベント・スポーツ会場",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.3,
        ),
        box(
            428, 246, 236, 94,
            "レストハウス「水郷」",
            [
                "公園の景色を望む飲食・休憩",
                "三世代での立ち寄りに便利",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
        ),
        box(
            684, 246, 234, 94,
            "霞浦の湯（日帰り入浴）",
            [
                "湖畔の２階浴場から霞ヶ浦一望",
                "開館時間・休館日は公式確認",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 下段：運動・遊具・駐車場帯
        floor_band(372, 110, "運動・\n遊具帯", "#f2f4f8"),
        box(
            148, 384, 270, 86,
            "ツェッペリン号・ローラー滑り台",
            [
                "飛行船型ジャングルジム（記念遊具）",
                "全長約４５メートルの長い滑り台",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.2, line_size=10.2,
        ),
        box(
            438, 384, 240, 86,
            "水郷の滝・ジョギングコース",
            [
                "落差約５メートルの滝・紅葉名所",
                "外周１周約１，５８０メートル",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.2, line_size=10.2,
        ),
        box(
            698, 384, 220, 86,
            "体育館・プール・駐車場",
            [
                "無料駐車場・文化体育会館",
                "テニスコート・夏期プール併設",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.4, line_size=10.2,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="492" y1="148" x2="510" y2="148" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="722" y1="148" x2="740" y2="148" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="320" y1="246" x2="320" y2="204" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="546" y1="384" x2="546" y2="342" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="808" y1="384" x2="808" y2="342" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="霞ヶ浦総合公園 園内施設概念図",
        subtitle="風車・湖岸・水郷桜イルミ",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "風車・イルミ中心"),
            (TEAL, TEAL_EDGE, "自然学習館"),
            (GREEN, GREEN_EDGE, "植物園・広場"),
            (WATER, WATER_EDGE, "日帰り温浴"),
            (WARM, WARM_EDGE, "大型遊具"),
            (SLATE, SLATE_EDGE, "体育・駐車場"),
        ],
        source_label="土浦市公式案内",
    )


def build_wakayama_farm_svg() -> str:
    body = "\n  ".join([
        # 上段：入場・茶屋・駐車場帯
        floor_band(84, 110, "入口・\n茶屋帯", "#f6f0e4"),
        box(
            148, 96, 368, 86,
            "受付・駐車場・総合案内",
            [
                "通常入場料と土日祝ライトアップ料金の案内窓口",
                "日帰り散策・事前予約不要（最新休業日は公式確認）",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            540, 96, 378, 86,
            "竹の茶屋（竹器でお抹茶体験）",
            [
                "竹の器でいただくお抹茶と季節のひととき",
                "ライトアップ開催時の夜間提供日あり",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.4,
            badge="喫茶", badge_fill=WARM_EDGE,
        ),

        # 中段：竹林散策・冬ライトアップ帯
        floor_band(212, 146, "竹林・\n光回遊帯", "#ebf4e9"),
        box(
            148, 224, 444, 122,
            "孟宗竹林 散策ルート（見渡す限りの竹林）",
            [
                "昼は緑と木漏れ日、夜は幻想的な竹林ライトアップ",
                "冬季限定「竹林ライトアップ」で竹あかり演出を展開",
                "土日祝開催（年末１２／２８・２９特別点灯・年末年始休業）",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13.5, line_size=10.5,
            badge="主役", badge_fill=GREEN_EDGE,
        ),
        box(
            612, 224, 306, 122,
            "竹あかり・撮影スポット",
            [
                "暗がりに浮かぶ竹林と灯りの調和",
                "三世代・大人・カップルの散策向き",
                "足元と防寒に気をつけて見学",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.2, line_size=10.5,
            badge="夜景", badge_fill=ROSE_EDGE,
        ),

        # 下段：自然体験・工作帯
        floor_band(374, 108, "体験・\n季節帯", "#f3f5f8"),
        box(
            148, 386, 250, 84,
            "ハンモック・休憩空間",
            [
                "竹林を見上げながら休める場所",
                "ゆったり過ごす半日コース向き",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            418, 386, 240, 84,
            "竹工作・ものづくり体験",
            [
                "竹を使った親子向けの体験活動",
                "受付条件・料金は公式確認",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            678, 386, 240, 84,
            "季節の収穫体験エリア",
            [
                "たけのこ・栗など季節の味覚",
                "実施時期は農場の最新情報へ",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="516" y1="139" x2="538" y2="139" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="332" y1="182" x2="332" y2="222" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="729" y1="182" x2="729" y2="222" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="592" y1="285" x2="610" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="273" y1="346" x2="273" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="538" y1="346" x2="538" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="若竹の杜 若山農場 園内エリア概念図",
        subtitle="竹林散策・竹あかり・体験",
        body=body,
        legend=[
            (GREEN, GREEN_EDGE, "孟宗竹林散策"),
            (ROSE, ROSE_EDGE, "竹あかり演出"),
            (GOLD_LIGHT, GOLD, "お抹茶処"),
            (TEAL, TEAL_EDGE, "ハンモック休憩"),
            (WARM, WARM_EDGE, "竹工作体験"),
            (BLUE, BLUE_EDGE, "季節収穫体験"),
        ],
        source_label="若山農場公式案内",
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
            "kanagawa",
            "sagamiko-mori-mori",
            build_sagamiko_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（山麓イルミ・山頂・温泉ゾーン）",
                        "src": "assets/diagrams/kanagawa/sagamiko-mori-mori/overview.svg",
                        "alt": "さがみ湖MORI MORIの正面ゲート、光の花畑・光の海・大トンネル、パディントン タウン、虹のリフト、山頂エリア、キャンプ場、相模湖温泉うるりの配置を示した純日本語の概念図",
                        "caption": "公式の園内マップおよびイルミリオン案内をもとに主要ゾーンのつながりを整理した概念図です。最新配置・開催日は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式園内案内をもとに構成した概念図）",
                        "official_map_url": "https://www.sagamiko-resort.jp/map/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.sagamiko-resort.jp/map/",
                    "zones": [
                        {"label": "正面ゲート・ウェルカム広場", "summary": "路線バス乗降口・駐車場から入り、遊園地エリアとキャンプエリアへ分岐する入口"},
                        {"label": "光の花畑・光の海・大トンネル", "summary": "山麓の斜面に広がる中心ゾーン。音楽連動ショー「オトイルミ」は点灯後毎時00/15/30/45分上演"},
                        {"label": "パディントン タウン", "summary": "光の汽車やミニコースターなど家族・親子で楽しめる体験型エリア"},
                        {"label": "虹のリフト（16時以降無料）", "summary": "光の虹の上を移動して山頂エリアへ向かう連絡リフト"},
                        {"label": "山頂エリア", "summary": "お山のかんらんしゃ・光の森・光の空中アスレチックなど展望と見どころが集中"},
                        {"label": "キャンプ・相模湖温泉 うるり", "summary": "ワイルドクッキングガーデンや宿泊キャンプ、併設の日帰り温浴施設"},
                    ],
                    "note": "概念図です。営業カレンダー・料金区分（A/B/C）・最新配置は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.sagamiko-resort.jp/illumillion/",
                        "https://www.sagamiko-resort.jp/map/",
                    ],
                },
                "search_keywords": ["さがみ湖イルミリオン", "さがみ湖モリモリ", "虹のリフト", "オトイルミ", "相模湖温泉うるり", "イルミネーション"],
            },
        ),
        (
            "ibaraki",
            "kawachi-fureai-park",
            build_kawachi_fureai_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（不動免沼と光の回遊路・駐車場案内）",
                        "src": "assets/diagrams/ibaraki/kawachi-fureai-park/overview.svg",
                        "alt": "かわち水と緑のふれあい公園の不動免沼、外周散策路、イルミネーション展示エリア、クリスマス特別催事、有料駐車場、利用マナーを示した純日本語の概念図",
                        "caption": "河内町の公式案内をもとに不動免沼を囲む回遊構成と点灯期間の駐車場運用を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（河内町公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.town.ibaraki-kawachi.lg.jp/page/page003313.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.town.ibaraki-kawachi.lg.jp/page/page003313.html",
                    "zones": [
                        {"label": "不動免沼（中央の水面）", "summary": "公園周囲を囲む約50万球のイルミネーションが水面に映り込む中心景観"},
                        {"label": "外周散策路・撮影エリア", "summary": "入園無料で一周できる平坦な散策路。春には八重桜も楽しめる"},
                        {"label": "イルミネーション展示エリア", "summary": "2026年11月3日〜2027年2月14日・17:30〜21:30点灯（荒天時・最新情報は公式確認）"},
                        {"label": "特別催事・駐車場（原則有料）", "summary": "点灯期間の駐車場は町外月〜木300円・金〜日祝500円（町内無料券あり）。12月19日は特別運用"},
                    ],
                    "note": "概念図です。駐車場料金・無料券発行・特別イベント日程は河内町公式ホームページをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.town.ibaraki-kawachi.lg.jp/page/page003313.html",
                        "https://www.town.ibaraki-kawachi.lg.jp/page/page003317.html",
                    ],
                },
                "search_keywords": ["かわちイルミネーション", "かわち水と緑のふれあい公園", "不動免沼", "河内町", "イルミネーション"],
            },
        ),
        (
            "ibaraki",
            "kasumigaura-sogo-park",
            build_kasumigaura_sogo_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内施設概念図（風車・湖岸・水郷桜イルミ）",
                        "src": "assets/diagrams/ibaraki/kasumigaura-sogo-park/overview.svg",
                        "alt": "霞ヶ浦総合公園のオランダ型風車、ネイチャーセンター、水生植物園・花蓮園、多目的広場、レストハウス水郷、霞浦の湯、ツェッペリン号、水郷の滝、駐車場の配置を示した純日本語の概念図",
                        "caption": "土浦市の公式施設案内をもとに霞ヶ浦湖岸の主要施設とイルミネーション中心エリアを整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（土浦市公式施設案内をもとに構成した概念図）",
                        "official_map_url": "https://www.city.tsuchiura.lg.jp/kasumigaurasogokoen/page001068.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.city.tsuchiura.lg.jp/kasumigaurasogokoen/page001068.html",
                    "zones": [
                        {"label": "オランダ型風車", "summary": "高さ25m・羽直径20mのシンボル。水郷桜イルミネーション（約19万球）の中心"},
                        {"label": "ネイチャーセンター・水生植物園", "summary": "淡水魚展示・2階野鳥観察コーナー・湖岸のアシ原やアサザ観察"},
                        {"label": "多目的広場・レストハウス「水郷」", "summary": "芝生・イベント広場と公園を望む飲食・休憩拠点"},
                        {"label": "霞浦の湯（日帰り入浴）", "summary": "霞ヶ浦を一望する湖畔の入浴施設"},
                        {"label": "ツェッペリン号・水郷の滝・体育施設", "summary": "飛行船型ジャングルジム、約45mローラー滑り台、外周ジョギングコース、無料駐車場"},
                    ],
                    "note": "概念図です。各施設の開館時間・休館日・イルミネーション最新予定は土浦市公式ホームページをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.city.tsuchiura.lg.jp/kasumigaurasogokoen/page001068.html",
                        "https://www.city.tsuchiura.lg.jp/kanko-bunka-sports/sangyobunkajigyodan/event-info/suigosakura-illumination/page021941.html",
                    ],
                },
                "search_keywords": ["霞ヶ浦総合公園", "水郷桜イルミネーション", "オランダ型風車", "ネイチャーセンター", "霞浦の湯", "イルミネーション"],
            },
        ),
        (
            "tochigi",
            "wakayama-farm-bamboo-forest",
            build_wakayama_farm_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（竹林散策・竹あかり・体験ゾーン）",
                        "src": "assets/diagrams/tochigi/wakayama-farm-bamboo-forest/overview.svg",
                        "alt": "若竹の杜 若山農場の受付・駐車場、竹の茶屋、孟宗竹林散策ルート、竹あかり撮影スポット、ハンモック、竹工作、季節の収穫体験エリアの配置を示した純日本語の概念図",
                        "caption": "若山農場の公式案内をもとに竹林散策・冬季竹林ライトアップ・各種体験の構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（若山農場公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.wakayamafarm.com/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.wakayamafarm.com/",
                    "zones": [
                        {"label": "受付・駐車場・竹の茶屋", "summary": "入場窓口と駐車場、竹器でお抹茶を味わえる喫茶スペース"},
                        {"label": "孟宗竹林散策ルート・竹あかり", "summary": "広大な竹林散策と土日祝（および年末特別日12/28・29）の夜間ライトアップ"},
                        {"label": "ハンモック・竹工作", "summary": "竹林を見上げて休めるハンモック空間と親子向けの竹工作体験"},
                        {"label": "季節の収穫体験エリア", "summary": "たけのこ・栗など時期に応じた収穫体験（実施条件は公式確認）"},
                    ],
                    "note": "概念図です。ライトアップ開催日・年末年始休業（12/30〜1/3）・体験料金は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.wakayamafarm.com/",
                    ],
                },
                "search_keywords": ["若山農場", "若竹の杜", "竹林ライトアップ", "竹あかり", "宇都宮", "イルミネーション"],
            },
        ),
    ]

    for area_code, fid, svg_text, entry in targets:
        svg_text = svg_text.replace("2026年12月25日", "2026年12月26日")
        assert_pure_japanese_svg(svg_text, f"{area_code}/{fid}")
        out_svg = BASE_DIR / "assets" / "diagrams" / area_code / fid / "overview.svg"
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text(svg_text, encoding="utf-8")
        print(f"WROTE {out_svg.relative_to(BASE_DIR)} ({len(svg_text.encode('utf-8'))} bytes, 0 ASCII text)")
        merge_registry(area_code, fid, entry)


if __name__ == "__main__":
    main()
