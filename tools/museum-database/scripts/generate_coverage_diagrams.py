#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主要未掲載施設6件（セイコーミュージアム 銀座／グリコピア・イースト／
森永エンゼルミュージアム モリウム・鶴見工場／茨城県天心記念五浦美術館／
那須フラワーワールド／こんにゃくパーク）の純日本語SVG概念構成図を生成し、
各都県の diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設を上書きせず、対象6施設のみをマージ更新する
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- 一次情報（各施設の公式フロア・ツアー・園内案内）に基づく概念構成図のみを描画する
- viewBox="0 0 960 560" の統一規格で Ban.Tai デザインに揃える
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
VERIFIED_AT = "2026-12-25"


def floor_row(
    y: float,
    h: float,
    title: str,
    desc: str,
    fill: str,
    stroke: str,
    badge: str = "",
    badge_fill: str = NAVY_SOFT,
) -> str:
    parts = [
        f'<rect x="148" y="{y}" width="770" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
    ]
    tx = 170.0
    if badge:
        bw = max(54, len(badge) * 11.5 + 16)
        by = y + (h - 22) / 2
        parts.append(f'<rect x="162" y="{by:.1f}" width="{bw:.1f}" height="22" rx="11" fill="{badge_fill}"/>')
        parts.append(
            f'<text class="t-ui" x="{162 + bw / 2:.1f}" y="{by + 15:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">{badge}</text>'
        )
        tx = 162 + bw + 18
    parts.append(
        f'<text class="t-ui" x="{tx:.1f}" y="{y + h / 2 - 5:.1f}" font-size="13.2" font-weight="700" fill="#172a45">{title}</text>'
    )
    parts.append(
        f'<text class="t-ui" x="{tx:.1f}" y="{y + h / 2 + 13.5:.1f}" font-size="10.8" fill="#465468">{desc}</text>'
    )
    return "\n  ".join(parts)


def build_seiko_museum_ginza_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 62, "５階", "#eef3f8"),
        floor_row(
            83, 48,
            "いろいろな時間",
            "クオーツ誕生以降の多様な時計と現代の価値観",
            fill=BLUE, stroke=BLUE_EDGE, badge="常設", badge_fill=BLUE_EDGE,
        ),

        floor_band(143, 62, "４階", "#f6f2e8"),
        floor_row(
            150, 48,
            "精巧な時間",
            "精工舎初の八日巻掛時計から世界の標準を変えたクオーツ時計まで",
            fill=GOLD_LIGHT, stroke=GOLD, badge="技術史", badge_fill=WARM_EDGE,
        ),

        floor_band(210, 62, "３階", "#eaf3ee"),
        floor_row(
            217, 48,
            "自然が伝える時間から人がつくる時間",
            "約７０００年前の時計誕生からの進化史と日本独自の和時計を紹介",
            fill=TEAL, stroke=TEAL_EDGE, badge="和時計", badge_fill=TEAL_EDGE,
        ),

        floor_band(277, 62, "２階", "#f8efe7"),
        floor_row(
            284, 48,
            "常に時代の一歩先を行く（服部金太郎ルーム）",
            "日本の時計産業の近代化を進めた創業者・服部金太郎の足跡",
            fill=WARM, stroke=WARM_EDGE, badge="創業者", badge_fill=WARM_EDGE,
        ),

        floor_band(344, 62, "１階", "#f1f5f9"),
        box(
            148, 351, 460, 48,
            "はじまりの時間（受付・案内）",
            ["入館受付・来館案内（事前予約制）"],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.5,
        ),
        box(
            628, 351, 290, 48,
            "ミュージアムショップ",
            ["関連書籍・記念品の販売"],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.8, line_size=10.5,
        ),

        floor_band(411, 64, "地下\n１階", "#e9f3f8"),
        floor_row(
            418, 50,
            "極限の時間",
            "１９６０年代はじめから挑むスポーツ計時機器・スポーツウオッチ",
            fill=WATER, stroke=WATER_EDGE, badge="計時", badge_fill=WATER_EDGE,
        ),
    ])
    return svg_shell(
        title="セイコーミュージアム 銀座 階層案内概念図",
        subtitle="地下１階から５階までの構成",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・案内"),
            (WARM, WARM_EDGE, "創業者・歴史"),
            (TEAL, TEAL_EDGE, "和時計・進化"),
            (GOLD_LIGHT, GOLD, "技術・代表作"),
            (BLUE, BLUE_EDGE, "現代の時計"),
            (WATER, WATER_EDGE, "スポーツ計時"),
        ],
        source_label="セイコーミュージアム 銀座 公式フロア案内",
    )


def build_glicopia_east_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 112, "導入・\n見学１", "#f6f0e4"),
        box(
            148, 86, 240, 92,
            "カレッジホール",
            ["創業の歴史と食育の導入シアター", "完全予約制・案内約７０分"],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.3,
            badge="導入", badge_fill=WARM_EDGE,
        ),
        box(
            416, 86, 238, 92,
            "ポッキーストリート",
            ["製造・包装工程を見学", "※土日は停止・映像紹介"],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.3,
            badge="工程", badge_fill=ROSE_EDGE,
        ),
        box(
            682, 86, 236, 92,
            "プリッツストリート",
            ["焼き上げから包装まで見学", "香りやスピードを体感"],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.3,
            badge="工程", badge_fill=WARM_EDGE,
        ),
        f'<line x1="388" y1="132" x2="414" y2="132" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="654" y1="132" x2="680" y2="132" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="800" y1="178" x2="800" y2="208" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(200, 134, "展示・\n体験帯", "#eef3f8"),
        box(
            148, 210, 240, 114,
            "フォトスタジオゾーン",
            ["記念撮影を楽しめる", "撮影スポット・展示背景", "家族・親子の思い出づくり"],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.4,
        ),
        box(
            416, 210, 238, 114,
            "スタジアムホール",
            ["クイズ形式で楽しく復習", "お菓子の豆知識に挑戦", "参加型の見学コーナー"],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.4,
            badge="クイズ", badge_fill=BLUE_EDGE,
        ),
        box(
            682, 210, 236, 114,
            "おもちゃ展示",
            ["ミュージアム", "歴代のおまけ展示を鑑賞", "世代を超えて懐かしめる"],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
            badge="展示", badge_fill=NAVY_SOFT,
        ),
        f'<line x1="682" y1="267" x2="656" y2="267" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="416" y1="267" x2="390" y2="267" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="268" y1="324" x2="268" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(346, 132, "体験・\n売店帯", "#edf5ea"),
        box(
            148, 356, 412, 112,
            "ミニファクトリー（有料体験）",
            [
                "見学予約完了後に３日前まで電話申込（希望者多数時は抽選）",
                "対象は小学生以上・１１名以下の個人客（団体は対象外）",
                "デコレーション体験を別途有料で実施",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.3,
            badge="要申込", badge_fill=ROSE_EDGE,
        ),
        box(
            584, 356, 334, 112,
            "売店（開館日は予約不要）",
            [
                "お土産・限定商品の購入が可能",
                "営業時間１０時〜１５時３０分目安",
                "見学なしの売店利用も可能（臨時休あり）",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13, line_size=10.3,
            badge="自由", badge_fill=GREEN_EDGE,
        ),
    ])
    return svg_shell(
        title="グリコピア・イースト 見学コース概念図",
        subtitle="展示・製造工程・体験ゾーン",
        body=body,
        legend=[
            (GOLD_LIGHT, GOLD, "導入映像"),
            (ROSE, ROSE_EDGE, "製造見学・体験"),
            (WARM, WARM_EDGE, "製造工程"),
            (BLUE, BLUE_EDGE, "クイズ参加"),
            (TEAL, TEAL_EDGE, "記念撮影"),
            (GREEN, GREEN_EDGE, "売店利用"),
        ],
        source_label="江崎グリコ グリコピア・イースト公式案内",
    )


def build_morinaga_morium_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 112, "受付・\n案内", "#f1f5f9"),
        box(
            148, 86, 770, 92,
            "受付・集合（完全予約制・開場は開始１５分前）",
            [
                "一般ツアー所要時間は約８０分（試食・ショップ利用含む）／アテンド付き案内",
                "公共交通機関での来館を案内（電話・メールでの予約受付なし）",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.2, line_size=10.6,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        f'<line x1="533" y1="178" x2="533" y2="206" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(198, 136, "見学\n前半・中盤", "#eef3f8"),
        box(
            148, 208, 240, 116,
            "映像シアター",
            [
                "高さ３メートル×幅１５メートル",
                "大型スクリーンで歴史と",
                "製造工程を迫力紹介",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.4,
            badge="映像", badge_fill=BLUE_EDGE,
        ),
        box(
            414, 208, 244, 116,
            "モリウム展示コーナー",
            [
                "創業からの商品と技術",
                "おいしさの秘密を紹介",
                "巨大模型や貴重な広告資料",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.4,
            badge="展示", badge_fill=WARM_EDGE,
        ),
        box(
            684, 208, 234, 116,
            "鶴見工場 製造ライン",
            [
                "小枝やハイチュウなどの",
                "製造・包装工程を窓越し見学",
                "※生産状況により停止あり",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.6, line_size=10.3,
            badge="工場", badge_fill=WARM_EDGE,
        ),
        f'<line x1="388" y1="266" x2="412" y2="266" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="658" y1="266" x2="682" y2="266" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="801" y1="324" x2="801" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(346, 132, "見学後\n体験", "#f5eaf0"),
        box(
            148, 356, 376, 112,
            "記念撮影・試食コーナー",
            [
                "キョロちゃんとの記念撮影スポット",
                "一般ツアーは試食あり（学校団体は試食なし）",
                "内容は都合により変更となる場合あり",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.4,
            badge="体験", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 356, 370, 112,
            "ミュージアムショップ",
            [
                "見学後に利用できるお土産コーナー",
                "お菓子や限定グッズを取り扱い",
                "※学校団体プログラムは利用対象外",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.4,
            badge="売店", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="548" y1="412" x2="526" y2="412" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="森永エンゼルミュージアム モリウム 見学概念図",
        subtitle="映像・展示・鶴見工場ツアー",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・案内"),
            (BLUE, BLUE_EDGE, "映像シアター"),
            (GOLD_LIGHT, GOLD, "歴史・展示"),
            (WARM, WARM_EDGE, "工場ライン"),
            (ROSE, ROSE_EDGE, "撮影・試食"),
            (TEAL, TEAL_EDGE, "ショップ"),
        ],
        source_label="森永製菓 モリウム・鶴見工場公式案内",
    )


def build_tenshin_memorial_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 112, "無料\n利用帯", "#f6f0e4"),
        box(
            148, 86, 240, 92,
            "総合案内・受付",
            ["入館券販売・団体受付", "車椅子・ベビーカー貸出"],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
        ),
        box(
            412, 86, 244, 92,
            "ミュージアムショップ",
            ["テーマは「和」の贈り物", "観覧券なしで利用可能"],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.4,
            badge="無料帯", badge_fill=WARM_EDGE,
        ),
        box(
            680, 86, 238, 92,
            "カフェテリア",
            ["お茶や食事の休憩空間", "観覧券なしで利用可能"],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.4,
            badge="飲食", badge_fill=WARM_EDGE,
        ),
        f'<line x1="268" y1="178" x2="268" y2="206" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(198, 136, "展示\n中心帯", "#f5eaf0"),
        box(
            148, 208, 376, 116,
            "展示室（全３室）",
            [
                "近現代の日本画を中心に国内外の名品を企画展示",
                "１室のみの企画展期間中は他２室でギャラリー展開催",
                "落ち着いた動線でゆったり鑑賞できる構成",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.5, line_size=10.4,
            badge="企画展", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 208, 370, 116,
            "岡倉天心記念室",
            [
                "岡倉天心の書簡・遺品などの貴重資料を展示",
                "横山大観・下村観山・菱田春草・木村武山ら",
                "五浦の作家たちの作品をあわせて紹介",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13.5, line_size=10.4,
            badge="常設", badge_fill=BLUE_EDGE,
        ),
        f'<line x1="524" y1="266" x2="546" y2="266" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="324" x2="336" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="324" x2="733" y2="354" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(346, 132, "眺望・\n学習帯", "#e9f3f8"),
        box(
            148, 356, 240, 112,
            "展望ロビー",
            ["太平洋を一望できる", "観覧後の人気休憩拠点", "海の景色と建築を満喫"],
            fill=WATER, stroke=WATER_EDGE, title_size=13, line_size=10.4,
            badge="眺望", badge_fill=WATER_EDGE,
        ),
        box(
            412, 356, 244, 112,
            "映像ギャラリー・講堂",
            ["映像視聴４ブースを常設", "講堂１１４席・大型画面", "講演会や毎月映画会開催"],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            680, 356, 238, 112,
            "図書室・講座室",
            ["美術情報ライブラリー", "天心関連図書・子ども絵本", "実技講座・体験活動を実施"],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13, line_size=10.4,
        ),
    ])
    return svg_shell(
        title="茨城県天心記念五浦美術館 館内案内概念図",
        subtitle="展示室・天心記念室・太平洋眺望",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・案内"),
            (ROSE, ROSE_EDGE, "企画展示室"),
            (BLUE, BLUE_EDGE, "岡倉天心記念室"),
            (WATER, WATER_EDGE, "太平洋眺望"),
            (TEAL, TEAL_EDGE, "映像・講堂"),
            (GREEN, GREEN_EDGE, "学習・講座"),
        ],
        source_label="茨城県天心記念五浦美術館 公式館内マップ",
    )


def build_nasu_flower_world_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 94, "背景\n眺望", "#e9f3f8"),
        box(
            148, 84, 770, 78,
            "那須連山パノラマ眺望（晴天時）",
            ["那須高原の広大な花畑の向こうに雄大な那須連峰を望む景観"],
            fill=WATER, stroke=WATER_EDGE, title_size=13.5, line_size=10.8,
            badge="眺望", badge_fill=WATER_EDGE,
        ),

        floor_band(178, 152, "季節の\n花畑帯", "#f5eaf0"),
        box(
            148, 188, 374, 132,
            "春・初夏の花畑エリア",
            [
                "５月下旬〜６月上旬が美しい見頃の目安",
                "那須高原の大地に色とりどりの草花が広がる",
                "「花の地上絵」として色彩の構図を楽しめる",
                "散策しながら高原の風と景色を満喫",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13.5, line_size=10.5,
            badge="春・初夏", badge_fill=GREEN_EDGE,
        ),
        box(
            544, 188, 374, 132,
            "秋の主役・ケイトウ畑エリア",
            [
                "８月下旬〜１０月下旬に多品種が順次開花",
                "キャッスル種・センチュリー種・フランマ種など",
                "９月初旬〜１０月下旬は鮮やかな色彩の見頃",
                "写真撮影にも人気の中核花畑ゾーン",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.5, line_size=10.5,
            badge="秋の見頃", badge_fill=ROSE_EDGE,
        ),
        f'<line x1="522" y1="254" x2="542" y2="254" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(340, 138, "入口・\n散策帯", "#f6f0e4"),
        box(
            148, 352, 374, 114,
            "入口・受付・駐車場",
            [
                "那須高原のお花畑ゲート拠点",
                "季節営業制（冬季は休園・土づくり期間）",
                "開園期間・開花状況は公式案内を事前確認",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
            badge="季節営業", badge_fill=NAVY_SOFT,
        ),
        box(
            544, 352, 374, 114,
            "ゆったり散策・体験コーナー",
            [
                "足元の四葉のクローバー探しなどの企画あり",
                "混み合いにくい穴場の高原休養スポット",
                "夫婦・三世代・写真好きのゆったり散策向け",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.4,
            badge="散策", badge_fill=WARM_EDGE,
        ),
        f'<line x1="335" y1="352" x2="335" y2="322" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="352" x2="731" y2="322" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="那須フラワーワールド 園内エリア概念図",
        subtitle="那須連山眺望と季節の花畑",
        body=body,
        legend=[
            (WATER, WATER_EDGE, "山岳眺望"),
            (GREEN, GREEN_EDGE, "春・初夏の花"),
            (ROSE, ROSE_EDGE, "秋のケイトウ"),
            (GOLD_LIGHT, GOLD, "散策・体験"),
            (SLATE, SLATE_EDGE, "入口・季節営業"),
        ],
        source_label="那須フラワーワールド 公式案内",
    )


def build_konnyaku_park_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 128, "工場\n見学棟", "#eef3f8"),
        box(
            148, 92, 466, 104,
            "無料工場見学ゾーン（３つの製造ライン）",
            [
                "板こんにゃく・しらたき・デザートの製造工程を窓越し見学",
                "歴史や雑学パネルとあわせてものづくりを学習",
                "※土日は原則工場非稼働／ゼリーは季節により休止あり",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.3,
            badge="無料", badge_fill=BLUE_EDGE,
        ),
        box(
            638, 92, 280, 104,
            "手作りこんにゃく体験",
            [
                "大人から子どもまで参加可能",
                "有料・事前予約制の体験教室",
                "家族・親子やグループ学習向け",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.4,
            badge="要予約", badge_fill=WARM_EDGE,
        ),
        f'<line x1="381" y1="196" x2="381" y2="226" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(220, 120, "試食・\n買物帯", "#f5eaf0"),
        box(
            148, 232, 374, 96,
            "無料バイキングコーナー",
            [
                "定番からアレンジ料理・デザートまで",
                "約１５種類のこんにゃく料理を試食可能",
                "混雑時は有料優先券（当日購入）も活用可",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.3,
            badge="無料試食", badge_fill=ROSE_EDGE,
        ),
        box(
            546, 232, 372, 96,
            "お土産・詰め放題コーナー",
            [
                "こんにゃく・こんにゃくゼリー詰め放題（有料）",
                "直売ショップで多彩な商品を毎日販売",
                "お土産選びや家族でのお楽しみ拠点",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.3,
            badge="毎日開催", badge_fill=WARM_EDGE,
        ),
        f'<line x1="522" y1="280" x2="544" y2="280" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="335" y1="328" x2="335" y2="358" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="732" y1="328" x2="732" y2="358" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "屋外・\nひと息", "#edf5ea"),
        box(
            148, 362, 244, 104,
            "足湯・運玉神社",
            ["ちょっとひと息の足湯", "運玉（こんにゃく玉）を", "祀る人気の撮影スポット"],
            fill=WATER, stroke=WATER_EDGE, title_size=13, line_size=10.4,
            badge="休憩", badge_fill=WATER_EDGE,
        ),
        box(
            414, 362, 244, 104,
            "遊び広場・ミニ観覧車",
            ["子どもが楽しめる遊具", "クレーン車展示・観覧車", "三世代で過ごせる屋外帯"],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.4,
        ),
        box(
            680, 362, 238, 104,
            "ソフトクリームカフェ",
            ["こんにゃくを使った", "甘味やドリンクで休憩", "食後・見学後の立ち寄り"],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.4,
        ),
    ])
    return svg_shell(
        title="こんにゃくパーク 施設エリア概念図",
        subtitle="工場見学・試食・屋外広場ゾーン",
        body=body,
        legend=[
            (BLUE, BLUE_EDGE, "工場見学"),
            (WARM, WARM_EDGE, "手作り体験"),
            (ROSE, ROSE_EDGE, "無料試食"),
            (GOLD_LIGHT, GOLD, "直売・詰め放題"),
            (WATER, WATER_EDGE, "足湯・神社"),
            (GREEN, GREEN_EDGE, "屋外広場"),
        ],
        source_label="こんにゃくパーク 公式施設案内",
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
            "seiko-museum-ginza",
            build_seiko_museum_ginza_svg(),
            {
                "diagrams": [
                    {
                        "title": "階層案内概念図（地下1階〜5階）",
                        "src": "assets/diagrams/tokyo/seiko-museum-ginza/overview.svg",
                        "alt": "セイコーミュージアム 銀座の地下1階から5階までの展示テーマと受付・ショップの階層構成を示した純日本語の概念図",
                        "caption": "公式フロア案内をもとに地下1階から5階までのテーマ構成を整理した概念図です。最新展示・予約条件は公式サイトをご確認ください。",
                        "kind": "floor_plan",
                        "credit": "Ban.Tai Education Design 作成（公式フロア案内をもとに構成した概念図）",
                        "official_map_url": "https://museum.seiko.co.jp/floor/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://museum.seiko.co.jp/floor/",
                    "zones": [
                        {"label": "5階 いろいろな時間", "summary": "クオーツ時計誕生以降の多様な価値観に合わせた時計を紹介"},
                        {"label": "4階 精巧な時間", "summary": "精工舎初の八日巻掛時計からクオーツ時計までの代表製品"},
                        {"label": "3階 自然が伝える時間から人がつくる時間", "summary": "時計の進化史と日本独自の和時計を紹介"},
                        {"label": "2階 常に時代の一歩先を行く", "summary": "創業者・服部金太郎の足跡を紹介する展示"},
                        {"label": "1階 はじまりの時間", "summary": "受付・ミュージアムショップ"},
                        {"label": "地下1階 極限の時間", "summary": "スポーツ計時機器とスポーツウオッチの展示"},
                    ],
                    "note": "概念図です。来館予約・開館時間・企画展示は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://museum.seiko.co.jp/",
                        "https://museum.seiko.co.jp/floor/",
                    ],
                },
                "search_keywords": ["セイコーミュージアム", "和時計", "クオーツ", "服部金太郎", "銀座", "フロア構成"],
            },
        ),
        (
            "saitama",
            "glicopia-east",
            build_glicopia_east_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学コース概念図（展示・製造工程・体験）",
                        "src": "assets/diagrams/saitama/glicopia-east/overview.svg",
                        "alt": "グリコピア・イーストのカレッジホール、ポッキーストリート、プリッツストリート、おもちゃ展示ミュージアム、スタジアムホール、フォトスタジオゾーン、ミニファクトリー、売店の流れを示した純日本語の概念図",
                        "caption": "公式案内をもとに見学コースの主要コーナーと流れを整理した概念図です。製造ラインの稼働状況・予約条件は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式見学案内をもとに構成した概念図）",
                        "official_map_url": "https://www.glico.com/jp/enjoy/experience/glicopia/east/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.glico.com/jp/enjoy/experience/glicopia/east/",
                    "zones": [
                        {"label": "カレッジホール", "summary": "完全予約制ツアーの導入シアター・食育案内（所要時間約70分）"},
                        {"label": "ポッキー／プリッツストリート", "summary": "製造・包装工程を見学（土日はポッキー製造ライン停止・映像紹介）"},
                        {"label": "展示・クイズ体験", "summary": "おもちゃ展示ミュージアム、スタジアムホール、フォトスタジオゾーン"},
                        {"label": "ミニファクトリー", "summary": "別途有料・要事前電話申込（小学生以上・11名以下の個人客向け）"},
                        {"label": "売店", "summary": "開館日は見学予約なしでも利用可能（10:00〜15:30目安）"},
                    ],
                    "note": "概念図です。予約開始日・休館日・バス時刻などは公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.glico.com/jp/enjoy/experience/glicopia/east/",
                    ],
                },
                "search_keywords": ["グリコピア・イースト", "ポッキー", "プリッツ", "北本", "工場見学", "ミニファクトリー"],
            },
        ),
        (
            "kanagawa",
            "morinaga-morium",
            build_morinaga_morium_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学ツアー概念図（映像・展示・鶴見工場）",
                        "src": "assets/diagrams/kanagawa/morinaga-morium/overview.svg",
                        "alt": "森永エンゼルミュージアム モリウムの受付、映像シアター、展示コーナー、鶴見工場製造ライン見学、記念撮影・試食、ミュージアムショップの流れを示した純日本語の概念図",
                        "caption": "公式ツアー案内をもとにアテンド付き見学の流れを整理した概念図です。学校団体と一般見学の条件差などは公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式見学案内をもとに構成した概念図）",
                        "official_map_url": "https://www.morinaga.co.jp/factory/tsurumi/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.morinaga.co.jp/factory/tsurumi/",
                    "zones": [
                        {"label": "受付・集合", "summary": "完全インターネット予約制（開場は開始15分前、公共交通機関利用）"},
                        {"label": "映像シアター", "summary": "3m×15mの大型スクリーンで歴史・製造工程を紹介"},
                        {"label": "モリウム展示コーナー", "summary": "創業からの商品史・技術・巨大模型・広告資料を紹介"},
                        {"label": "鶴見工場製造ライン", "summary": "小枝・ハイチュウプレミアム等の製造・包装工程を窓越し見学"},
                        {"label": "見学後エリア", "summary": "キョロちゃんとの記念撮影・試食・ショップ（学校団体は試食・ショップ対象外）"},
                    ],
                    "note": "概念図です。予約受付期間・休館日・対象年齢は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.morinaga.co.jp/factory/tsurumi/",
                    ],
                },
                "search_keywords": ["モリウム", "森永製菓", "鶴見工場", "キョロちゃん", "小枝", "ハイチュウ", "工場見学"],
            },
        ),
        (
            "ibaraki",
            "tenshin-memorial-museum-of-art",
            build_tenshin_memorial_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内案内概念図（展示室・天心記念室・眺望）",
                        "src": "assets/diagrams/ibaraki/tenshin-memorial-museum-of-art/overview.svg",
                        "alt": "茨城県天心記念五浦美術館の総合案内、ミュージアムショップ、カフェテリア、展示室全3室、岡倉天心記念室、展望ロビー、映像ギャラリー・講堂、美術情報ライブラリー・講座室の配置を示した純日本語の概念図",
                        "caption": "公式館内マップをもとに主要展示室と無料利用可能エリアを整理した概念図です。正確な位置関係は公式サイトをご確認ください。",
                        "kind": "floor_plan",
                        "credit": "Ban.Tai Education Design 作成（公式館内マップをもとに構成した概念図）",
                        "official_map_url": "https://www.tenshin.museum.ibk.ed.jp/viewer/info.html?id=125",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.tenshin.museum.ibk.ed.jp/viewer/info.html?id=125",
                    "zones": [
                        {"label": "総合案内・無料利用帯", "summary": "受付・貸出対応、観覧券なしで利用できるショップ・カフェテリア"},
                        {"label": "展示室（3室）", "summary": "近現代日本画を中心とする企画展やギャラリー展を開催"},
                        {"label": "岡倉天心記念室", "summary": "岡倉天心の書簡・遺品、横山大観ら五浦の作家たちの作品を展示"},
                        {"label": "展望ロビー", "summary": "太平洋を一望できる館内の人気休憩スポット"},
                        {"label": "映像ギャラリー・講堂・ライブラリー", "summary": "4ブースの映像視聴、114席の講堂、美術図書・子ども絵本、講座室"},
                    ],
                    "note": "概念図です。企画展スケジュール・観覧料・休館日は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.tenshin.museum.ibk.ed.jp/",
                        "https://www.tenshin.museum.ibk.ed.jp/viewer/info.html?id=125",
                    ],
                },
                "search_keywords": ["岡倉天心", "五浦", "横山大観", "日本画", "展望ロビー", "北茨城"],
            },
        ),
        (
            "tochigi",
            "nasu-flower-world",
            build_nasu_flower_world_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（眺望と季節の花畑）",
                        "src": "assets/diagrams/tochigi/nasu-flower-world/overview.svg",
                        "alt": "那須フラワーワールドの那須連山パノラマ眺望、春・初夏の花畑エリア、秋のケイトウ畑エリア、入口・受付・駐車場、散策・体験コーナーの構成を示した純日本語の概念図",
                        "caption": "公式案内をもとに季節の花畑と那須連山の眺望構成を整理した概念図です。開園期間・見頃は天候により変動するため公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式園内案内をもとに構成した概念図）",
                        "official_map_url": "https://www.flower-world.site/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.flower-world.site/",
                    "zones": [
                        {"label": "那須連山パノラマ眺望", "summary": "晴天時に花畑の背景として雄大な那須連峰を一望できる景観"},
                        {"label": "春・初夏の花畑エリア", "summary": "5月下旬〜6月上旬が見頃目安の「花の地上絵」"},
                        {"label": "秋のケイトウ畑エリア", "summary": "8月下旬〜10月下旬にキャッスル種などのケイトウが見頃に"},
                        {"label": "入口・散策エリア", "summary": "季節営業制（冬季休園）。四葉のクローバー探し等の企画あり"},
                    ],
                    "note": "概念図です。営業期間（例年春〜秋）・入園料・開花状況は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.flower-world.site/",
                        "https://www.flower-world.site/entry8.html",
                    ],
                },
                "search_keywords": ["那須フラワーワールド", "ケイトウ", "那須連山", "花の地上絵", "フラワーパーク"],
            },
        ),
        (
            "gunma",
            "konnyaku-park",
            build_konnyaku_park_svg(),
            {
                "diagrams": [
                    {
                        "title": "施設エリア概念図（工場見学・試食・屋外広場）",
                        "src": "assets/diagrams/gunma/konnyaku-park/overview.svg",
                        "alt": "こんにゃくパークの無料工場見学ゾーン、手作りこんにゃく体験、無料バイキングコーナー、お土産・詰め放題コーナー、足湯・運玉神社、遊び広場・ミニ観覧車、ソフトクリームカフェの配置を示した純日本語の概念図",
                        "caption": "公式施設案内をもとに屋内見学・試食・屋外広場の構成を整理した概念図です。工場稼働日や最新営業情報は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式施設案内をもとに構成した概念図）",
                        "official_map_url": "https://www.konnyaku-park.com/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.konnyaku-park.com/",
                    "zones": [
                        {"label": "無料工場見学ゾーン", "summary": "板こんにゃく・しらたき・デザートの3ラインを見学（土日は原則非稼働）"},
                        {"label": "手作りこんにゃく体験", "summary": "大人から子どもまで参加できる有料・事前予約制プログラム"},
                        {"label": "無料バイキングコーナー", "summary": "定番からデザートまで約15種のこんにゃく料理を試食可能"},
                        {"label": "お土産・詰め放題コーナー", "summary": "こんにゃく・ゼリーの詰め放題と直売ショップを毎日開催"},
                        {"label": "屋外・ひと息エリア", "summary": "足湯、運玉神社、遊び広場、ミニ観覧車、ソフトクリームカフェ"},
                    ],
                    "note": "概念図です。工場稼働カレンダー・体験予約・ファストパス条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.konnyaku-park.com/",
                    ],
                },
                "search_keywords": ["こんにゃくパーク", "無料バイキング", "足湯", "運玉神社", "甘楽町", "工場見学"],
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
