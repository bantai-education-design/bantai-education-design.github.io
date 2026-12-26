#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
写真1枚のみの人気工場見学6施設および道の駅ららん藤岡（計7施設）の
純日本語SVG概念構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設を上書きせず、対象7施設のみをマージ更新する
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- 一次情報（各施設・自治体の公式見学案内）に基づく概念構成図のみを描画する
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


def build_mint_saitama_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n受付帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "正門・造幣さいたま博物館入口",
            [
                "さいたま新都心駅東口から徒歩約１２分",
                "博物館（展示室のみ約３０分）は予約不要・駐車場なし",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "見学区分・所要時間の目安",
            [
                "展示室のみ：予約不要（約３０分）",
                "工場＋博物館：事前予約等の案内を確認（約９０分）",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13, line_size=10.4,
            badge="案内", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "展示・\n工程帯", "#eef3f8"),
        box(
            148, 226, 386, 118,
            "博物館展示室（歴史・勲章・メダル）",
            [
                "造幣局の沿革や貨幣製造のあゆみを紹介",
                "日本の勲章コーナー・オリンピック入賞メダル展示",
                "金属工芸や偽造防止技術など学びの要素が豊富",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13.2, line_size=10.5,
            badge="展示", badge_fill=BLUE_EDGE,
        ),
        box(
            558, 226, 360, 118,
            "工場見学通路（貨幣製造工程）",
            [
                "プルーフ貨幣などの製造工程を順路沿いに見学",
                "ガラス越しに作業現場と精密な検査工程を観察",
                "業務の都合により工場見学できない場合あり",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13.2, line_size=10.5,
            badge="工程", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "売店・\n帰路帯", "#f6f0e4"),
        box(
            148, 386, 420, 84,
            "構内ミントショップ（貨幣セット・工芸品）",
            [
                "営業時間：午前９時〜午後４時３０分（休館日は公式確認）",
                "貨幣セット・金属工芸品・記念グッズを販売",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
        ),
        box(
            592, 386, 326, 84,
            "桜のさんぽ道・企画展（季節案内）",
            [
                "春の構内公開や季節ごとの企画展示を実施",
                "開館日（水曜・年末年始休館）は公式案内を確認",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="534" y1="285" x2="556" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="358" y1="344" x2="358" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="738" y1="344" x2="738" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="造幣さいたま博物館 館内・見学概念図",
        subtitle="展示室・工場見学通路",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・受付"),
            (BLUE, BLUE_EDGE, "博物館展示室"),
            (TEAL, TEAL_EDGE, "工場見学通路"),
            (WARM, WARM_EDGE, "構内ショップ"),
            (GREEN, GREEN_EDGE, "季節公開・周辺"),
        ],
        source_label="造幣局公式案内",
    )


def build_lotte_urawa_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "講義・\n導入帯", "#f6f0e4"),
        box(
            148, 96, 372, 88,
            "受付・おかしの学校 講義会場",
            [
                "ＪＲ武蔵浦和駅西口から徒歩約５分（完全予約制）",
                "大型スクリーン映像と「おかしの教科書」で楽しく予習",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.4,
            badge="受付", badge_fill=NAVY_SOFT,
        ),
        box(
            544, 96, 374, 88,
            "映像・展示（歴史・持続可能な取組）",
            [
                "ロッテのおかしヒストリー・おかし大百科を紹介",
                "食の安全・安心や環境への取り組みを学ぶ導入時間",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.4,
            badge="学び", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "見学・\n観察帯", "#f5eaf0"),
        box(
            148, 226, 360, 118,
            "２つの見学コース（当日稼働で決定）",
            [
                "「パイの実 見学コース」：層とチョコの秘密",
                "「ガーナチョコレート 見学コース」：カカオと口どけ",
                "どちらのコースになるかは当日の稼働状況次第",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.2, line_size=10.5,
            badge="コース", badge_fill=ROSE_EDGE,
        ),
        box(
            532, 226, 386, 118,
            "製造ライン特別観察・教科書クイズ",
            [
                "実際の製造ラインを間近で観察できる専用ルート",
                "「おかしの教科書」に載ったクイズの答え探し",
                "所要時間は全体で約９０分（公式予約枠に準拠）",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13.2, line_size=10.5,
            badge="観察", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "記念・\nお土産帯", "#f3f6f1"),
        box(
            148, 386, 372, 84,
            "みんなで記念撮影スポット",
            [
                "見学終了後に思い出を残せる記念撮影タイム",
                "家族・学校・三世代の記憶づくりにおすすめ",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
        ),
        box(
            544, 386, 374, 84,
            "お土産（ロッテのおかしプレゼント）",
            [
                "見学の最後にロッテのおかしをおみやげとして進呈",
                "オンラインのリモートセミナー（約４５分）も実施",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="520" y1="140" x2="542" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="184" x2="334" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="508" y1="285" x2="530" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="344" x2="334" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="725" y1="344" x2="725" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="ロッテ浦和工場 おかしの学校 概念図",
        subtitle="講義・２コース・記念体験",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・講義会場"),
            (GOLD_LIGHT, GOLD, "映像・展示学習"),
            (ROSE, ROSE_EDGE, "２つの見学コース"),
            (TEAL, TEAL_EDGE, "製造ライン観察"),
            (WARM, WARM_EDGE, "記念撮影・お土産"),
        ],
        source_label="ロッテ公式案内",
    )


def build_kirin_yokohama_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "受付・\n原料帯", "#f6f0e4"),
        box(
            148, 96, 368, 88,
            "受付・ツアー開始（事前予約制）",
            [
                "キリン一番搾りおいしさ実感ツアー（所要約９０分）",
                "２０歳以上１，０００円・１９歳以下無料（月曜休館）",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.3,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            540, 96, 378, 88,
            "五感で学ぶ原料体感・映像展示",
            [
                "ビールの主原料「麦芽」と「ホップ」を体感",
                "臨場感ある映像と麦汁の飲み比べで製法を紹介",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
            badge="体感", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "見学・\n試飲帯", "#eef4f9"),
        box(
            148, 226, 356, 118,
            "製造・パッケージング工程見学",
            [
                "ツアー前半の工場見学（約６５分）で工程を案内",
                "ライン稼働時は見学通路から実際の製造を観察",
                "休止日の場合は映像でわかりやすく紹介",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.4,
            badge="見学", badge_fill=TEAL_EDGE,
        ),
        box(
            528, 226, 390, 118,
            "試飲会場（約２５分・おかわり選択）",
            [
                "社内資格スタッフが注ぐできたての一番搾り等",
                "１杯目に加え５種から２杯まで選択可（当日内容準拠）",
                "運転予定者・２０歳未満は清涼飲料・ノンアル提供",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.3,
            badge="試飲", badge_fill=WARM_EDGE,
        ),

        floor_band(374, 108, "飲食・\n注意帯", "#f4f6f1"),
        box(
            148, 386, 382, 84,
            "併設レストラン・ショップ（敷地内）",
            [
                "ツアー前後に立ち寄れる食事・買い物スポット",
                "営業日・予約条件は公式サイトで最新案内を確認",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.3,
        ),
        box(
            554, 386, 364, 84,
            "予約・安全利用のポイント",
            [
                "１ヶ月前の１日８時から予約受付（日本語案内のみ）",
                "２０歳未満は保護者同伴・飲酒運転は厳禁",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="516" y1="140" x2="538" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="332" y1="184" x2="332" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="504" y1="285" x2="526" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="339" y1="344" x2="339" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="723" y1="344" x2="723" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="キリンビール横浜工場 ツアー概念図",
        subtitle="見学６５分・試飲２５分",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・予約開始"),
            (GOLD_LIGHT, GOLD, "原料体感・映像"),
            (TEAL, TEAL_EDGE, "製造工程見学"),
            (WARM, WARM_EDGE, "試飲会場"),
            (GREEN, GREEN_EDGE, "レストラン・売店"),
            (BLUE, BLUE_EDGE, "予約・安全注意"),
        ],
        source_label="キリンビール公式案内",
    )


def build_mentai_oarai_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n駐車帯", "#f4f0e7"),
        box(
            148, 96, 404, 88,
            "正面入口・無料駐車場（予約不要）",
            [
                "入場無料・年中無休（平日９時〜１７時／土日祝〜１８時）",
                "普通車１２０台・大型バス１２台の無料駐車場を完備",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13, line_size=10.3,
            badge="無料", badge_fill=GREEN_EDGE,
        ),
        box(
            576, 96, 342, 88,
            "施設サービス・設備案内",
            [
                "車いす貸出・多目的トイレ・自動体外式除細動器設置",
                "団体見学は公式フォームから事前予約",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
            badge="設備", badge_fill=BLUE_EDGE,
        ),

        floor_band(214, 142, "見学・\n学び帯", "#f6eff4"),
        box(
            148, 226, 360, 118,
            "明太子ギャラリー（遊んで学ぶ）",
            [
                "明太子の歴史や原料の生態を楽しく知る展示",
                "子どもから大人・三世代まで一緒に回遊可能",
                "写真撮影スポットとしても人気の屋内空間",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.2, line_size=10.5,
            badge="展示", badge_fill=ROSE_EDGE,
        ),
        box(
            532, 226, 386, 118,
            "明太子工場見学通路（ガラス越し）",
            [
                "塩漬けや熟成など実際の製造工程を無料見学",
                "工場稼働時間は９時〜１６時３０分が目安",
                "日曜・祝日は製造が休止している場合あり",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13.2, line_size=10.5,
            badge="工場", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "直売・\n飲食帯", "#f7f1e6"),
        box(
            148, 386, 376, 84,
            "できたて明太子 工場直売ショップ",
            [
                "工場でつくられたばかりの明太子や限定品を販売",
                "各種電子決済やクレジットカードにも対応",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
        ),
        box(
            548, 386, 370, 84,
            "フードコーナー（明太子グルメ）",
            [
                "平日９時３０分〜１６時３０分／土日祝〜１７時",
                "大洗港第二埠頭内の立ち寄り飲食・休憩拠点",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="334" y1="184" x2="334" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="508" y1="285" x2="530" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="344" x2="733" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="めんたいパーク大洗 館内エリア概念図",
        subtitle="工場見学・直売・飲食",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・無料駐車場"),
            (ROSE, ROSE_EDGE, "明太子ギャラリー"),
            (TEAL, TEAL_EDGE, "工場見学通路"),
            (GOLD_LIGHT, GOLD, "工場直売ショップ"),
            (WARM, WARM_EDGE, "フードコーナー"),
        ],
        source_label="めんたいパーク公式案内",
    )


def build_asahi_ibaraki_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "受付・\n導入帯", "#f4f0e7"),
        box(
            148, 96, 372, 88,
            "１階エントランスホール・受付",
            [
                "つくばエクスプレス守谷駅から送迎等（完全予約制）",
                "２０歳以上１，０００円・小学生以上３００円",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.3,
            badge="受付", badge_fill=NAVY_SOFT,
        ),
        box(
            544, 96, 374, 88,
            "ワイドスクリーン映像シアター",
            [
                "迫力の大画面映像でビールづくりの世界観を体感",
                "営業時間：９時３０分〜１６時５０分（休業日は公式確認）",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
            badge="映像", badge_fill=BLUE_EDGE,
        ),

        floor_band(214, 142, "没入・\n製造帯", "#eef4f9"),
        box(
            148, 226, 368, 118,
            "発酵タンク体感エリア（酵母の目線）",
            [
                "光と映像の演出で発酵タンクの内部を表現",
                "品質・鮮度向上の工夫を五感で味わう空間",
                "小さなお子さま連れでも楽しめる体験演出",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.4,
            badge="発酵", badge_fill=TEAL_EDGE,
        ),
        box(
            540, 226, 378, 118,
            "充填ライン没入体験エリア",
            [
                "缶の上に乗ったような目線で充填工程を体感",
                "圧倒的なスピードと製造スケールを映像演出",
                "工場ならではの臨場感あふれる見学ルート",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.4,
            badge="充填", badge_fill=ROSE_EDGE,
        ),

        floor_band(374, 108, "試飲・\n売店帯", "#f7f1e6"),
        box(
            148, 386, 372, 84,
            "試飲ホール（できたてを体験）",
            [
                "体験型コンテンツとともにできたての一杯を堪能",
                "運転者・２０歳未満は酒類不可（公式条件に準拠）",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
        ),
        box(
            544, 386, 374, 84,
            "ミュージアムショップ（閉店１６時４０分）",
            [
                "限定タンブラーやコースターなど記念品を販売",
                "ショップのみ利用希望時は事前電話で要確認",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="520" y1="140" x2="542" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="184" x2="731" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="516" y1="285" x2="538" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="332" y1="344" x2="332" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="344" x2="731" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="スーパードライミュージアム 概念構成図",
        subtitle="映像・発酵・試飲体験",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・エントランス"),
            (BLUE, BLUE_EDGE, "映像シアター"),
            (TEAL, TEAL_EDGE, "発酵体感"),
            (ROSE, ROSE_EDGE, "充填没入体験"),
            (GOLD_LIGHT, GOLD, "試飲ホール"),
            (WARM, WARM_EDGE, "ショップ"),
        ],
        source_label="アサヒビール公式案内",
    )


def build_new_ginger_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n舞台帯", "#f6eff4"),
        box(
            148, 96, 376, 88,
            "エントランス・イベントステージ",
            [
                "入館無料・ピンク色であふれる遊び心の空間",
                "巨大パッケージ・新生姜色のグランドピアノ展示",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.3,
            badge="入口", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 96, 370, 88,
            "季節催事・キャラクターふれあい",
            [
                "土日祝を中心にグリーティング等のイベント開催",
                "平日限定の大型エア展示など訪れる日ごとに発見",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.8, line_size=10.3,
            badge="催事", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "展示・\n体験帯", "#eef3f8"),
        box(
            148, 226, 368, 118,
            "展示・学びエリア（食育・歴史）",
            [
                "新生姜誕生物語・パッケージギャラリー",
                "畑から栽培・下漬け・国内製品化までのこだわり",
                "映像ライブラリー・シアタールームを併設",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=13, line_size=10.4,
            badge="学び", badge_fill=BLUE_EDGE,
        ),
        box(
            540, 226, 378, 118,
            "体験・撮影アトラクションエリア",
            [
                "ジンジャー神社・新生姜の部屋・音の廊下",
                "世界一大きな新生姜ヘッド・エアギターステージ",
                "レシピの壁（家庭向けレシピ・協力店紹介）",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13, line_size=10.4,
            badge="体験", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "飲食・\n売店帯", "#f7f1e6"),
        box(
            148, 386, 372, 84,
            "カフェニュージンジャー（併設飲食）",
            [
                "全メニューに岩下の新生姜を使用したユニークな構成",
                "見学後のひと休みやランチにおすすめ",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
        ),
        box(
            544, 386, 374, 84,
            "ミュージアムショップ（お土産）",
            [
                "限定グッズ・新生姜商品・コラボ食品が豊富",
                "休館日・最新営業時間は公式サイトを確認",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="516" y1="285" x2="538" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="344" x2="334" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="344" x2="731" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="岩下の新生姜ミュージアム 館内概念図",
        subtitle="展示・体験・カフェ",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "入口・ステージ"),
            (BLUE, BLUE_EDGE, "展示・食育"),
            (TEAL, TEAL_EDGE, "体験・撮影"),
            (GOLD_LIGHT, GOLD, "併設カフェ"),
            (GREEN, GREEN_EDGE, "ショップ"),
        ],
        source_label="岩下の新生姜ミュージアム公式案内",
    )


def build_laran_fujioka_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "交通・\n入口帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "高速道路直結・一般道駐車場",
            [
                "上信越道藤岡インター脇（上り休憩所からも利用可）",
                "入場・駐車無料（土日祝混雑時は臨時駐車場あり）",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.3,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "高速バスターミナル（待合所・案内）",
            [
                "市内循環バスや各方面の高速バスが発着する拠点",
                "トイレ・送迎車専用駐車場を備えた玄関口",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
            badge="交通", badge_fill=BLUE_EDGE,
        ),

        floor_band(214, 142, "広場・\n遊具帯", "#f6eff4"),
        box(
            148, 226, 392, 118,
            "ふれあい広場（噴水・小川・光の演出）",
            [
                "夏は水遊び、秋冬は約２０万球のイルミネーション",
                "開催目安：１０月２４日〜１月３１日（１７〜２２時）",
                "ステージ催事や花壇（千年紫藤周辺）も楽しめる",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13, line_size=10.4,
            badge="中心", badge_fill=ROSE_EDGE,
        ),
        box(
            564, 226, 354, 118,
            "メルヘンプラザ（ミニ遊園地）",
            [
                "シンボルであるミニ観覧車やメリーゴーラウンド",
                "各１００円（１２〜３月は営業時間３０分短縮）",
                "冬期は観覧車ナイトツアーの開催日あり",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13, line_size=10.4,
            badge="遊具", badge_fill=WARM_EDGE,
        ),

        floor_band(374, 108, "花・食\n交流帯", "#ebf4e9"),
        box(
            148, 386, 372, 84,
            "花の交流館（展示・カフェ・花屋）",
            [
                "開館：１０時〜１８時（元日休館・３月頃らん展）",
                "館内にカフェ・生花店・お菓子店を併設",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.3,
        ),
        box(
            544, 386, 374, 84,
            "農産物直売所・お土産・グルメ広場",
            [
                "地元の旬の野菜・果物や飲食店が集まるエリア",
                "ドライブ休憩と家族・三世代の散策を両立",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.3,
        ),

        # 帯をまたぐ矢印（帯の上に描画）
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="540" y1="285" x2="562" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="344" x2="334" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="731" y1="344" x2="731" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="道の駅ららん藤岡 園内エリア概念図",
        subtitle="光・観覧車・花の交流館",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "駐車場・直結口"),
            (BLUE, BLUE_EDGE, "バスターミナル"),
            (ROSE, ROSE_EDGE, "ふれあい広場・光"),
            (WARM, WARM_EDGE, "メルヘンプラザ"),
            (GREEN, GREEN_EDGE, "花の交流館"),
            (GOLD_LIGHT, GOLD, "直売・グルメ"),
        ],
        source_label="道の駅ららん藤岡公式案内",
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
            "saitama",
            "mint-museum-saitama",
            build_mint_saitama_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内・見学ルート概念図（展示室・工場見学通路・ショップ）",
                        "src": "assets/diagrams/saitama/mint-museum-saitama/overview.svg",
                        "alt": "造幣さいたま博物館の正門・入口、博物館展示室、工場見学通路、構内ミントショップ、桜のさんぽ道のつながりを示した純日本語の概念図",
                        "caption": "造幣局の公式案内をもとに展示室と工場見学通路の流れを整理した概念図です。見学枠や最新条件は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（造幣局公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.mint.go.jp/enjoy/plant/plant-saitama/plant_visit_museum_saitama.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.mint.go.jp/enjoy/plant/plant-saitama/plant_visit_museum_saitama.html",
                    "zones": [
                        {"label": "正門・博物館入口", "summary": "JRさいたま新都心駅東口徒歩約12分。展示室のみ（約30分）は予約不要、駐車場なし"},
                        {"label": "博物館展示室", "summary": "造幣局の沿革・日本の勲章コーナー・オリンピック入賞メダルなどを展示"},
                        {"label": "工場見学通路", "summary": "プルーフ貨幣の製造工程などを順路に沿って見学（工場＋博物館は約90分）"},
                        {"label": "構内ミントショップ", "summary": "貨幣セットや金属工芸品を販売（9:00〜16:30）"},
                    ],
                    "note": "概念図です。工場見学の実施状況・開館カレンダー・予約要否は造幣局公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.mint.go.jp/enjoy/plant/plant-saitama/plant_visit_museum_saitama.html",
                        "https://www.mint.go.jp/buy/mint-shop/coin_mint_shop_sai.html",
                    ],
                },
                "search_keywords": ["造幣さいたま博物館", "造幣局", "工場見学", "勲章", "オリンピックメダル", "ミントショップ"],
            },
        ),
        (
            "saitama",
            "lotte-urawa-factory",
            build_lotte_urawa_svg(),
            {
                "diagrams": [
                    {
                        "title": "工場見学コース概念図（おかしの学校・製造ライン観察）",
                        "src": "assets/diagrams/saitama/lotte-urawa-factory/overview.svg",
                        "alt": "ロッテ浦和工場 おかしの学校の講義会場、パイの実・ガーナチョコレートの2見学コース、製造ライン観察、記念撮影・お土産の流れを示した純日本語の概念図",
                        "caption": "ロッテ公式見学案内をもとに約90分の体験の流れを整理した概念図です。見学コースは当日の稼働状況で決まります。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（ロッテ公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.lotte.co.jp/kengaku/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.lotte.co.jp/kengaku/",
                    "zones": [
                        {"label": "講義会場・映像展示", "summary": "大型スクリーンと「おかしの教科書」で歴史や安全・環境への取り組みを学習"},
                        {"label": "2つの見学コース", "summary": "「パイの実 見学コース」「ガーナチョコレート 見学コース」（当日稼働状況により決定）"},
                        {"label": "製造ライン特別観察", "summary": "教科書のクイズを探しながら実際の製造工程を観察"},
                        {"label": "記念撮影・お土産", "summary": "思い出の記念撮影とロッテのおかしプレゼント（オンラインセミナー約45分もあり）"},
                    ],
                    "note": "概念図です。予約受付日時・対象年齢・最新条件はロッテ公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.lotte.co.jp/kengaku/",
                    ],
                },
                "search_keywords": ["ロッテ浦和工場", "おかしの学校", "パイの実", "ガーナチョコレート", "工場見学"],
            },
        ),
        (
            "kanagawa",
            "kirin-beer-yokohama-factory",
            build_kirin_yokohama_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学ツアー概念図（一番搾りおいしさ実感ツアー約90分）",
                        "src": "assets/diagrams/kanagawa/kirin-beer-yokohama-factory/overview.svg",
                        "alt": "キリンビール横浜工場の受付、原料体感・映像展示、製造工程見学、試飲会場、併設レストラン・ショップの流れを示した純日本語の概念図",
                        "caption": "キリンビール公式ツアー案内をもとに見学65分・試飲25分の構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（キリンビール公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.kirin.co.jp/experience/factory/yokohama/event/is.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.kirin.co.jp/experience/factory/yokohama/event/is.html",
                    "zones": [
                        {"label": "受付・予約ツアー開始", "summary": "事前予約制。20歳以上1,000円・19歳以下無料（月曜休館・1ヶ月前の1日8時予約開始）"},
                        {"label": "原料体感・映像展示", "summary": "麦芽・ホップ体感や麦汁の飲み比べ、臨場感ある映像紹介"},
                        {"label": "製造・パッケージング見学", "summary": "工場見学約65分。ライン休止日は映像による紹介"},
                        {"label": "試飲会場（約25分）", "summary": "1杯目に加え5種から2杯まで選択可（運転者・20歳未満は清涼飲料・ノンアルコール）"},
                    ],
                    "note": "概念図です。試飲銘柄・レストラン営業時間・最新の参加費規定はキリンビール公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.kirin.co.jp/experience/factory/yokohama/",
                        "https://www.kirin.co.jp/experience/factory/yokohama/event/is.html",
                    ],
                },
                "search_keywords": ["キリンビール横浜工場", "一番搾り", "ビール工場見学", "生麦", "工場見学"],
            },
        ),
        (
            "ibaraki",
            "mentai-park-oarai",
            build_mentai_oarai_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内エリア概念図（工場見学・ギャラリー・直売・飲食）",
                        "src": "assets/diagrams/ibaraki/mentai-park-oarai/overview.svg",
                        "alt": "めんたいパーク大洗の正面入口・無料駐車場、明太子ギャラリー、工場見学通路、できたて直売ショップ、フードコーナーの配置を示した純日本語の概念図",
                        "caption": "かねふく公式案内をもとに無料見学と直売・飲食ゾーンの配置を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（めんたいパーク公式案内をもとに構成した概念図）",
                        "official_map_url": "https://mentai-park.com/ooarai/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://mentai-park.com/ooarai/",
                    "zones": [
                        {"label": "正面入口・無料駐車場", "summary": "入場無料・年中無休。普通車120台・大型バス12台、団体のみ事前予約"},
                        {"label": "明太子ギャラリー", "summary": "明太子の原料や歴史を楽しく学べる屋内展示コーナー"},
                        {"label": "工場見学通路", "summary": "ガラス越しに無料見学可（稼働目安9:00〜16:30、日祝休止の場合あり）"},
                        {"label": "直売ショップ・フードコーナー", "summary": "できたて明太子の購入と明太子グルメが楽しめるエリア"},
                    ],
                    "note": "概念図です。営業時間・工場稼働日・飲食メニューの最新情報は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://mentai-park.com/ooarai/",
                    ],
                },
                "search_keywords": ["めんたいパーク大洗", "かねふく", "明太子", "大洗", "工場見学", "無料"],
            },
        ),
        (
            "ibaraki",
            "asahi-super-dry-museum-ibaraki",
            build_asahi_ibaraki_svg(),
            {
                "diagrams": [
                    {
                        "title": "ツアー体験概念図（映像・発酵・充填没入・試飲）",
                        "src": "assets/diagrams/ibaraki/asahi-super-dry-museum-ibaraki/overview.svg",
                        "alt": "スーパードライ ミュージアム（アサヒビール茨城工場）の1階受付、ワイドスクリーン映像シアター、発酵タンク体感エリア、充填ライン没入体験、試飲ホール、ショップの流れを示した純日本語の概念図",
                        "caption": "アサヒビール公式案内をもとに体験型ミュージアムツアーの構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（アサヒビール公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.asahibeer.co.jp/brewery/ibaraki/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.asahibeer.co.jp/brewery/ibaraki/",
                    "zones": [
                        {"label": "1階エントランス・受付", "summary": "完全予約制。20歳以上1,000円・小学生以上300円（障がい者割引あり）"},
                        {"label": "映像シアター", "summary": "ワイドスクリーンでブランドの世界観や取り組みを紹介"},
                        {"label": "発酵・充填体感エリア", "summary": "酵母目線での発酵演出と、缶に乗った目線の充填ライン没入体験"},
                        {"label": "試飲ホール・ショップ", "summary": "できたての一杯体験と限定グッズ販売（ショップ閉店16:40）"},
                    ],
                    "note": "概念図です。休館日・予約開始日時・送迎アクセスはアサヒビール公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.asahibeer.co.jp/brewery/ibaraki/",
                    ],
                },
                "search_keywords": ["スーパードライミュージアム", "アサヒビール茨城工場", "守谷", "ビール工場見学", "工場見学"],
            },
        ),
        (
            "tochigi",
            "new-ginger-museum",
            build_new_ginger_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内エリア概念図（展示・体験・カフェ・ショップ）",
                        "src": "assets/diagrams/tochigi/new-ginger-museum/overview.svg",
                        "alt": "岩下の新生姜ミュージアムのエントランス・イベントステージ、展示・学びエリア、体験・撮影アトラクション、カフェニュージンジャー、ショップの配置を示した純日本語の概念図",
                        "caption": "岩下の新生姜ミュージアム公式アトラクション案内をもとに主要ゾーンを整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://shinshoga-museum.com/attraction",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://shinshoga-museum.com/attraction",
                    "zones": [
                        {"label": "エントランス・ステージ", "summary": "巨大パッケージやグランドピアノ、土日祝のイベントやキャラクター企画を実施"},
                        {"label": "展示・学びエリア", "summary": "誕生物語・パッケージギャラリー・畑から食卓までのこだわり・シアタールーム"},
                        {"label": "体験・撮影エリア", "summary": "ジンジャー神社・新生姜の部屋・音の廊下・エアギターステージ・レシピの壁"},
                        {"label": "カフェ・ショップ", "summary": "全メニューに新生姜を使用したカフェと限定商品のショップ（入館無料）"},
                    ],
                    "note": "概念図です。休館日・イベント日程・カフェ営業時間は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://shinshoga-museum.com/",
                        "https://shinshoga-museum.com/attraction",
                    ],
                },
                "search_keywords": ["岩下の新生姜ミュージアム", "ジンジャー神社", "カフェニュージンジャー", "栃木市", "工場見学"],
            },
        ),
        (
            "gunma",
            "laran-fujioka",
            build_laran_fujioka_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（ふれあい広場・観覧車・花の交流館）",
                        "src": "assets/diagrams/gunma/laran-fujioka/overview.svg",
                        "alt": "道の駅ららん藤岡の駐車場・高速バスターミナル、噴水と小川のふれあい広場、メルヘンプラザ、花の交流館、農産物直売所・グルメ広場の配置を示した純日本語の概念図",
                        "caption": "道の駅ららん藤岡公式案内をもとに主要ゾーンと冬期イルミネーション空間を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.laranfujioka.com/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.laranfujioka.com/",
                    "zones": [
                        {"label": "駐車場・バスターミナル", "summary": "上信越道藤岡IC脇・藤岡PAからも直結、無料駐車場と高速バス発着所を完備"},
                        {"label": "ふれあい広場", "summary": "噴水と小川、ステージがあり、10/24〜1/31は約20万球の無料イルミネーション会場"},
                        {"label": "メルヘンプラザ", "summary": "ミニ観覧車・メリーゴーラウンド各100円（12〜3月は30分短縮・ナイトツアー日あり）"},
                        {"label": "花の交流館・直売所", "summary": "展示会・カフェ・花屋・菓子店の交流館と農産物直売所・飲食店街"},
                    ],
                    "note": "概念図です。営業時間・イルミネーション点灯時間・ナイトツアー日程は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.laranfujioka.com/",
                    ],
                },
                "search_keywords": ["ららん藤岡", "藤岡クロスパーク", "メルヘンプラザ", "花の交流館", "イルミネーション", "無料"],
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
