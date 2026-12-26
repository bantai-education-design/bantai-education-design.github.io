#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
写真・図解とも未整備だった残存11施設（公開中）の純日本語SVG概念構成図を生成し、
各都県の diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設（33施設）を上書き・削除せず、対象11施設のみマージする
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- 一次情報（各施設の公式フロア・ツアー・園内案内）に基づく概念構成図のみを描画する
- viewBox="0 0 960 560" の統一規格で Ban.Tai デザインに揃える
"""

from __future__ import annotations

from pathlib import Path

import generate_north_kanto_diagrams as gnd
from generate_coverage_diagrams import (
    assert_pure_japanese_svg,
    floor_row,
    merge_registry,
)
from generate_north_kanto_diagrams import (
    BLUE,
    BLUE_EDGE,
    FONT,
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


def build_kodaira_suzuki_site_museum_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 118, "導入・\n入口", "#f1f5f9"),
        box(
            148, 92, 370, 94,
            "入口・案内コーナー",
            [
                "入館無料・開館は水土日祝１０時〜１６時",
                "団体見学は休館日も事前相談可",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.2, line_size=10.5,
            badge="無料", badge_fill=SLATE_EDGE,
        ),
        box(
            542, 92, 376, 94,
            "国史跡「鈴木遺跡」概要",
            [
                "昭和４９年発見・令和３年国史跡指定",
                "石神井川源流部の後期旧石器時代遺跡",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13.2, line_size=10.5,
            badge="史跡", badge_fill=WARM_EDGE,
        ),

        floor_band(212, 134, "主展示・\n旧石器", "#eef3f8"),
        box(
            148, 224, 240, 110,
            "１２枚の文化層と地層標本",
            [
                "約３万８千〜１万６千年前の",
                "変遷をたどる層位展示",
                "折り重なる発掘の層を解説",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.2,
            badge="地層", badge_fill=WARM_EDGE,
        ),
        box(
            414, 224, 240, 110,
            "旧石器・黒曜石の現物展示",
            [
                "局部磨製石器や石器の破片",
                "武蔵野台地での暮らしと",
                "石器製作の技術を解説",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.4, line_size=10.2,
            badge="出土品", badge_fill=BLUE_EDGE,
        ),
        box(
            680, 224, 238, 110,
            "礫群（れきぐん）の遺構標本",
            [
                "料理に使った焼けた石の",
                "まとまりを標本で展示",
                "当時の生活痕跡を間近に観察",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.2, line_size=10.2,
            badge="遺構", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="388" y1="279" x2="412" y2="279" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="654" y1="279" x2="678" y2="279" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="534" y1="186" x2="534" y2="222" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(360, 120, "時代別・\n史跡", "#edf5ea"),
        box(
            148, 372, 370, 96,
            "市内の縄文・平安・江戸時代展示",
            [
                "小平市内出土の各時代遺構・遺物",
                "江戸時代の田んぼ等の歴史を解説",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13.0, line_size=10.5,
            badge="通史", badge_fill=GREEN_EDGE,
        ),
        box(
            542, 372, 376, 96,
            "史跡ガイダンス・発掘調査の歩み",
            [
                "１９７４年以降の調査成果と保存活用",
                "総括報告書の案内・地域学習の拠点",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.0, line_size=10.5,
            badge="学習", badge_fill=ROSE_EDGE,
        ),
        f'<line x1="534" y1="334" x2="534" y2="370" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="小平市鈴木遺跡資料館 展示構成概念図",
        subtitle="旧石器・時代別・史跡ガイダンス",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・案内"),
            (GOLD_LIGHT, GOLD, "史跡概要"),
            (WARM, WARM_EDGE, "地層・文化層"),
            (BLUE, BLUE_EDGE, "石器展示"),
            (TEAL, TEAL_EDGE, "遺構標本"),
            (GREEN, GREEN_EDGE, "各時代展示"),
        ],
        source_label="小平市公式 鈴木遺跡資料館案内",
    )


def build_saitama_flower_green_center_svg() -> str:
    body = "\n  ".join([
        floor_band(76, 64, "概要", "#edf5ea"),
        floor_row(
            82, 52,
            "花植木展示園（入園無料・安行の植木産地）",
            "県道吉場安行東京線を挟む西園・東園に約４，６００本・約２，０００品種を展示（開園９時〜）",
            fill=GOLD_LIGHT, stroke=GOLD, badge="入園無料", badge_fill=WARM_EDGE,
        ),

        f'<rect x="30" y="152" width="424" height="332" rx="10" fill="#f3f7f2" stroke="{GREEN_EDGE}" stroke-width="1.6"/>',
        f'<rect x="30" y="152" width="424" height="32" rx="10" fill="{GREEN_EDGE}"/>',
        f'<rect x="30" y="170" width="424" height="14" fill="{GREEN_EDGE}"/>',
        f'<text class="t-ui" x="242" y="173" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">西園エリア（受付・事務所側）</text>',

        box(
            48, 194, 388, 88,
            "事務所・受付（西園）",
            [
                "職員駐在・来園時の受付記帳・自販機",
                "ガイドツアー集合場所・赤ちゃんの駅",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.3,
            badge="受付", badge_fill=SLATE_EDGE,
        ),
        box(
            48, 290, 388, 88,
            "西園 展示植栽・季節の庭木",
            [
                "イロハモミジ・ハナミズキ・アオハダ等",
                "住宅向け樹木や四季の紅葉を鑑賞",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.3,
            badge="樹種", badge_fill=GREEN_EDGE,
        ),
        box(
            48, 386, 388, 88,
            "西園駐車場（無料）",
            [
                "普通車１０台・障がい者専用１台",
                "舗装園路・手すりで車いす散策可",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
            badge="駐車", badge_fill=BLUE_EDGE,
        ),

        f'<rect x="466" y="152" width="38" height="332" rx="6" fill="#e6e9ee" stroke="{SLATE_EDGE}" stroke-width="1.2"/>',
        f'<line x1="485" y1="160" x2="485" y2="476" stroke="#7a889c" stroke-width="2" stroke-dasharray="7 6"/>',
        f'<rect x="470" y="206" width="30" height="224" rx="5" fill="#faf8f3" stroke="#9aa6b8" stroke-width="1"/>',
        f'<text class="t-ui" x="485" y="232" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">県</text>',
        f'<text class="t-ui" x="485" y="250" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">道</text>',
        f'<text class="t-ui" x="485" y="276" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">吉</text>',
        f'<text class="t-ui" x="485" y="294" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">場</text>',
        f'<text class="t-ui" x="485" y="312" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">安</text>',
        f'<text class="t-ui" x="485" y="330" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">行</text>',
        f'<text class="t-ui" x="485" y="348" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">東</text>',
        f'<text class="t-ui" x="485" y="366" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">京</text>',
        f'<text class="t-ui" x="485" y="384" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">線</text>',

        f'<rect x="516" y="152" width="414" height="332" rx="10" fill="#f7f4f6" stroke="{TEAL_EDGE}" stroke-width="1.6"/>',
        f'<rect x="516" y="152" width="414" height="32" rx="10" fill="{TEAL_EDGE}"/>',
        f'<rect x="516" y="170" width="414" height="14" fill="{TEAL_EDGE}"/>',
        f'<text class="t-ui" x="723" y="173" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">東園エリア（花木・芝生広場側）</text>',

        box(
            534, 194, 378, 88,
            "東園 ツバキ・サザンカ・花木区画",
            [
                "ツバキ・サザンカ類を多数植栽",
                "四季咲きのバラや多様な鑑賞用樹木",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.8, line_size=10.3,
            badge="花木", badge_fill=ROSE_EDGE,
        ),
        box(
            534, 290, 378, 88,
            "芝生広場・特徴植栽コーナー",
            [
                "芝生広場でのびのび休憩・体験",
                "オーストラリア植物などの植栽区画",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.3,
            badge="広場", badge_fill=TEAL_EDGE,
        ),
        box(
            534, 386, 378, 88,
            "東園駐車場・駐輪スペース",
            [
                "無料駐車場・障がい者専用区画・駐輪場",
                "全体で普通車３８台分を整備",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.8, line_size=10.3,
            badge="駐車", badge_fill=WATER_EDGE,
        ),
    ])
    return svg_shell(
        title="埼玉県花と緑の振興センター 園内概念図",
        subtitle="西園・東園の２エリア構成",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・事務所"),
            (GREEN, GREEN_EDGE, "西園植栽"),
            (ROSE, ROSE_EDGE, "ツバキ・花木"),
            (TEAL, TEAL_EDGE, "芝生・特徴植栽"),
            (BLUE, BLUE_EDGE, "無料駐車場"),
        ],
        source_label="埼玉県花と緑の振興センター公式案内",
    )


def build_meiji_sakado_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 120, "受付・\n導入", "#f6f0e4"),
        box(
            148, 92, 360, 96,
            "受付・安全案内（完全予約制）",
            [
                "無料・所要約８０分・平日１日３回",
                "公共交通機関で来場・車両来場不可",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="予約", badge_fill=SLATE_EDGE,
        ),
        box(
            548, 92, 370, 96,
            "モノづくり紹介シアター",
            [
                "原料・素材の研究開発や品質管理",
                "安全・安心へのこだわりを映像紹介",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13.0, line_size=10.4,
            badge="映像", badge_fill=WARM_EDGE,
        ),
        f'<line x1="508" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(214, 124, "学習・\n製造１", "#f8efe7"),
        box(
            148, 226, 360, 100,
            "板チョコ世界観の見学通路",
            [
                "板チョコの中に入ったような空間",
                "ミルクチョコ・ツインクル製造ライン",
                "製造工程を間近に見学可能",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13.0, line_size=10.3,
            badge="工程", badge_fill=WARM_EDGE,
        ),
        box(
            548, 226, 370, 100,
            "カカオ農園イメージ見学通路",
            [
                "貴重なカカオ豆の現物を観察",
                "カカオマスの香り体験・歴史と栄養",
                "チョコレートの原料を楽しく学習",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=13.0, line_size=10.3,
            badge="原料", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="548" y1="276" x2="510" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "製造２・\n案内", "#eef3f8"),
        box(
            148, 364, 410, 102,
            "アポロ見学ライン（月面・宇宙探検）",
            [
                "月面から宇宙船のゲートをくぐる演出",
                "わくわく宇宙探検気分で見学できる",
                "アポロの製造工程を間近に観察",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.0, line_size=10.3,
            badge="製造", badge_fill=ROSE_EDGE,
        ),
        box(
            582, 364, 336, 102,
            "見学時の確認事項・案内",
            [
                "土日・工場休業日は見学会休止",
                "ファミリー見学会は４歳以上対象",
                "最新日程・予約枠は公式サイト確認",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.3,
            badge="注意", badge_fill=BLUE_EDGE,
        ),
        f'<line x1="733" y1="188" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="328" y1="326" x2="328" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="明治なるほどファクトリー坂戸 見学順路図",
        subtitle="カカオ学習と製造ライン体験",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・案内"),
            (GOLD_LIGHT, GOLD, "映像紹介"),
            (TEAL, TEAL_EDGE, "カカオ学習"),
            (WARM, WARM_EDGE, "板チョコ工程"),
            (ROSE, ROSE_EDGE, "アポロ工程"),
            (BLUE, BLUE_EDGE, "確認事項"),
        ],
        source_label="明治なるほどファクトリー坂戸公式案内",
    )


def build_nakamuraya_chukaman_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 120, "入口・\n第１帯", "#f6f0e4"),
        box(
            148, 92, 360, 96,
            "吹き抜けエントランス",
            [
                "巨大な中華まんオブジェでお出迎え",
                "記念撮影・完全予約制・所要約９０分",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="入口", badge_fill=SLATE_EDGE,
        ),
        box(
            548, 92, 370, 96,
            "第１ゾーン：シアター",
            [
                "キャラクターのニックとアンが登場",
                "中村屋と中華まんの歴史を映像解説",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13.0, line_size=10.4,
            badge="映像", badge_fill=WARM_EDGE,
        ),
        f'<line x1="508" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(214, 124, "第２・\n第３帯", "#eef3f8"),
        box(
            148, 226, 360, 100,
            "第３ゾーン：おいしさゾーン",
            [
                "具材パズルや手包み体感ゲーム",
                "オリジナル中華まん壁面メディアアート",
                "親子で楽しく復習できる体験展示",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.2,
            badge="体験", badge_fill=TEAL_EDGE,
        ),
        box(
            548, 226, 370, 100,
            "第２ゾーン：工場見学（約４００メートル）",
            [
                "具材・生地・包餡・発酵・蒸し・包装・検査",
                "触れる生地模型やクイズパネル付き",
                "ガラス越しにガイド先導で順番に見学",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.2, line_size=10.1,
            badge="工程", badge_fill=BLUE_EDGE,
        ),
        f'<line x1="548" y1="276" x2="510" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "第４・\n売店帯", "#f5eaf0"),
        box(
            148, 364, 380, 102,
            "第４ゾーン：キッチン（試食）",
            [
                "明るく広い試食スペースで味わう",
                "武蔵工場製造の出来立て肉まん試食",
                "五感で中華まんを締めくくる人気体験",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.0, line_size=10.3,
            badge="試食", badge_fill=ROSE_EDGE,
        ),
        box(
            558, 364, 360, 102,
            "ショップ・利用案内",
            [
                "ここだけの限定グッズを販売",
                "夏期休業（４月中旬〜８月中旬予定）あり",
                "対象小学生以上（未就学児は金曜のみ）",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13.0, line_size=10.2,
            badge="売店", badge_fill=WARM_EDGE,
        ),
        f'<line x1="528" y1="415" x2="556" y2="415" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="188" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="328" y1="326" x2="328" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="新宿中村屋 中華まんミュージアム 見学図",
        subtitle="公式４ゾーンと体験順路",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・受付"),
            (GOLD_LIGHT, GOLD, "シアター"),
            (BLUE, BLUE_EDGE, "工場見学"),
            (TEAL, TEAL_EDGE, "体験展示"),
            (ROSE, ROSE_EDGE, "試食キッチン"),
            (WARM, WARM_EDGE, "限定ショップ"),
        ],
        source_label="新宿中村屋 中華まんミュージアム公式案内",
    )


def build_glicopia_chiba_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 118, "導入・\n体感帯", "#f6f0e4"),
        box(
            148, 92, 240, 94,
            "シアタールーム",
            [
                "２００インチ大画面で２本上映",
                "創業者物語とアイスができるまで",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.1,
            badge="映像", badge_fill=WARM_EDGE,
        ),
        box(
            414, 92, 240, 94,
            "フォトスポット",
            [
                "高さ５メートル壁面の巨大ランナー",
                "家族・親子で思い出の記念撮影",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.1,
            badge="撮影", badge_fill=TEAL_EDGE,
        ),
        box(
            680, 92, 238, 94,
            "クリーンルーム",
            [
                "エアーシャワーの強風を体感",
                "食品工場の衛生管理を実体験",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.1,
            badge="衛生", badge_fill=SLATE_EDGE,
        ),
        f'<line x1="388" y1="139" x2="412" y2="139" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="654" y1="139" x2="678" y2="139" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(212, 128, "冷凍・\n製造帯", "#e9f3f8"),
        box(
            148, 222, 240, 108,
            "セブンティーン＆パピコ",
            [
                "完成アイスの包装工程を見学",
                "ガラス越し見学とアップ映像解説",
                "ライン停止時は動画で説明",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.2, line_size=10.0,
            badge="包装", badge_fill=ROSE_EDGE,
        ),
        box(
            414, 222, 240, 108,
            "パピコ製造ライン",
            [
                "容器へアイスを注入する工程",
                "ズームカメラ操作で間近に観察",
                "ずらりと並ぶ製品を見学",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.1,
            badge="製造", badge_fill=BLUE_EDGE,
        ),
        box(
            680, 222, 238, 108,
            "巨大冷凍庫体験",
            [
                "アイス保管庫の低温を疑似体験",
                "高齢者・体調不安時などは入室不可",
                "避けて通れる回避通路を用意",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.6, line_size=10.0,
            badge="体感", badge_fill=WATER_EDGE,
        ),
        f'<line x1="680" y1="276" x2="656" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="414" y1="276" x2="390" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(354, 126, "試食・\n体験帯", "#edf5ea"),
        box(
            148, 364, 240, 106,
            "パピコご試食コーナー",
            [
                "千葉アイス工場製のパピコを",
                "お一人様１本ご試食",
                "案内約７０分・無料・完全予約制",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.0,
            badge="試食", badge_fill=WARM_EDGE,
        ),
        box(
            414, 364, 250, 106,
            "グリコキッチン（有料・見学後）",
            [
                "冷やし固めてアイス手作り体験",
                "約４０〜５０分・１セット１５００円",
                "持ち帰り不可・８名迄当日受付",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.0, line_size=9.9,
            badge="有料体験", badge_fill=ROSE_EDGE,
        ),
        box(
            686, 364, 232, 106,
            "グリコショップ（売店）",
            [
                "お土産・お菓子の購入コーナー",
                "１６時３０分閉店（最終営業日注意）",
                "遅い回は見学前の購入を推奨",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.2, line_size=9.9,
            badge="売店", badge_fill=GREEN_EDGE,
        ),
        f'<line x1="388" y1="417" x2="412" y2="417" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="799" y1="186" x2="799" y2="220" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="268" y1="330" x2="268" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="グリコピア 千葉 見学コース概念図",
        subtitle="展示・製造・試食・体験",
        body=body,
        legend=[
            (GOLD_LIGHT, GOLD, "映像導入"),
            (WATER, WATER_EDGE, "冷凍庫体感"),
            (BLUE, BLUE_EDGE, "製造ライン"),
            (WARM, WARM_EDGE, "ご試食"),
            (ROSE, ROSE_EDGE, "有料体験"),
            (GREEN, GREEN_EDGE, "売店利用"),
        ],
        source_label="江崎グリコ グリコピア千葉公式案内",
    )


def build_megmilk_noda_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 120, "来館・\n導入", "#f1f5f9"),
        box(
            148, 92, 360, 96,
            "守衛所受付・見学館へ",
            [
                "完全予約制・開始１０分前まで集合",
                "検温・確認書記入・専用駐車場案内",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="受付", badge_fill=SLATE_EDGE,
        ),
        box(
            548, 92, 370, 96,
            "工場の概要説明",
            [
                "大規模自動化工場の仕組みを紹介",
                "水と緑の野田の立地と品質管理",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13.0, line_size=10.4,
            badge="説明", badge_fill=WARM_EDGE,
        ),
        f'<line x1="508" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(214, 124, "製造\nライン", "#eef3f8"),
        box(
            148, 226, 360, 100,
            "フルーツヨーグルト等の製造工程",
            [
                "ヨーグルトや乳飲料の製造ライン見学",
                "紙パック・容器への充填と包装",
                "※点検等で稼働停止の場合あり",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.2,
            badge="工程２", badge_fill=TEAL_EDGE,
        ),
        box(
            548, 226, 370, 100,
            "牛乳・飲料の紙パック製造ライン",
            [
                "おいしい牛乳や飲料の充填・包装工程",
                "コンピュータやロボットが働く自動化現場",
                "衛生的でスピーディな製造を見学",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.2,
            badge="工程１", badge_fill=BLUE_EDGE,
        ),
        f'<line x1="548" y1="276" x2="510" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "試飲・\n注意", "#edf5ea"),
        box(
            148, 364, 370, 102,
            "牛乳の試飲コーナー",
            [
                "見学の締めくくりに牛乳を試飲",
                "所要約８０分・参加費無料・定員４０名",
                "１日２回（１５時１５分回は団体のみ）",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13.0, line_size=10.2,
            badge="試飲", badge_fill=WARM_EDGE,
        ),
        box(
            542, 364, 376, 102,
            "見学時の主な注意点",
            [
                "コース内は階段１００段以上・ベビーカー不可",
                "館内に売店・レストランなし・持込飲食不可",
                "指定場所以外の撮影禁止・水土祝休館",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=13.0, line_size=10.1,
            badge="注意", badge_fill=ROSE_EDGE,
        ),
        f'<line x1="733" y1="188" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="328" y1="326" x2="328" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="雪印メグミルク 野田工場 見学順路概念図",
        subtitle="自動化製造ラインと牛乳試飲",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・守衛所"),
            (GOLD_LIGHT, GOLD, "概要説明"),
            (BLUE, BLUE_EDGE, "牛乳ライン"),
            (TEAL, TEAL_EDGE, "ヨーグルト等"),
            (WARM, WARM_EDGE, "牛乳試飲"),
            (ROSE, ROSE_EDGE, "注意点"),
        ],
        source_label="雪印メグミルク 野田工場公式案内",
    )


def build_hachimitsu_koubou_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 120, "受付・\n観察", "#f6f0e4"),
        box(
            148, 92, 360, 96,
            "店内集合場所・見学受付",
            [
                "１〜１４名は予約不要・無料参加",
                "１５名以上団体は要予約・駐車場１１０台",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="受付", badge_fill=SLATE_EDGE,
        ),
        box(
            548, 92, 370, 96,
            "ミツバチ見学・養蜂解説",
            [
                "養蜂家がミツバチの生態を分かりやすく案内",
                "※ミツバチに触る体験ではありません",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=13.0, line_size=10.3,
            badge="観察", badge_fill=GREEN_EDGE,
        ),
        f'<line x1="508" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(214, 124, "製造・\n醸造", "#f8efe7"),
        box(
            148, 226, 360, 100,
            "ミード専門醸造所（ミーダリー）",
            [
                "はちみつから造るお酒「ミード」",
                "国内有数の専門醸造所のこだわりを解説",
                "五感で学ぶ発酵と醸造の工程",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.8, line_size=10.2,
            badge="醸造", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 226, 370, 100,
            "採蜜・はちみつ瓶詰め工程",
            [
                "搾りたて純粋はちみつの製造工程",
                "千葉県内１０か所の養蜂場の取り組み紹介",
                "季節により特別採蜜体験企画も実施",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.8, line_size=10.2,
            badge="採蜜", badge_fill=WARM_EDGE,
        ),
        f'<line x1="548" y1="276" x2="510" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "試食・\n売店", "#eef3f8"),
        box(
            148, 364, 370, 102,
            "はちみつ試食・ミード試飲",
            [
                "搾りたて純粋はちみつやミードを味わう",
                "五感で楽しむ直営のテイスティング",
                "運転者・未成年者は飲酒不可",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=13.0, line_size=10.3,
            badge="試食飲", badge_fill=WARM_EDGE,
        ),
        box(
            548, 364, 370, 102,
            "直売ショップ・ソフトクリーム",
            [
                "純粋はちみつ・ピュアミード販売",
                "名物はちみつソフト・館内撮影自由",
                "バリアフリー対応・営業９時３０分〜１７時",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.2,
            badge="直売", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="518" y1="415" x2="546" y2="415" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="188" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="328" y1="326" x2="328" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="はちみつとミードのはちみつ工房 体験図",
        subtitle="養蜂・採蜜・醸造・試食の順路",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "受付・集合"),
            (GREEN, GREEN_EDGE, "ミツバチ観察"),
            (GOLD_LIGHT, GOLD, "採蜜・瓶詰め"),
            (ROSE, ROSE_EDGE, "ミード醸造"),
            (WARM, WARM_EDGE, "試食・試飲"),
            (TEAL, TEAL_EDGE, "直売・甘味"),
        ],
        source_label="はちみつ工房公式・君津市公式観光情報",
    )


def build_meiji_moriya_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 120, "入口・\n導入", "#f6f0e4"),
        box(
            148, 92, 360, 96,
            "施設入口・受付案内",
            [
                "キャラクターがお出迎え・所要７０分",
                "無料・完全予約制・開始１５分前入館",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="受付", badge_fill=SLATE_EDGE,
        ),
        box(
            548, 92, 370, 96,
            "モノづくり紹介シアター",
            [
                "生乳など原料や品質管理のこだわり",
                "明治の安全・安心な製造を映像紹介",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=13.0, line_size=10.4,
            badge="映像", badge_fill=WARM_EDGE,
        ),
        f'<line x1="508" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(214, 124, "学習・\n工程", "#eef3f8"),
        box(
            148, 226, 360, 100,
            "４面マルチスクリーンと製造ライン",
            [
                "大画面のコンピューター映像と実写解説",
                "いろいろなヨーグルトの製造ラインを見学",
                "発酵から包装までの工程を学習",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.2,
            badge="工程", badge_fill=BLUE_EDGE,
        ),
        box(
            548, 226, 370, 100,
            "乳酸菌の働き・研究コーナー",
            [
                "ヨーグルトに欠かせない乳酸菌の秘密",
                "明治の乳酸菌研究への取り組みを学習",
                "健康と食育の知識を楽しく習得",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.8, line_size=10.2,
            badge="研究", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="548" y1="276" x2="510" y2="276" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(352, 126, "撮影・\n案内", "#edf5ea"),
        box(
            148, 364, 380, 102,
            "ブルガリアヨーグルト記念撮影",
            [
                "専用フォトスポットで思い出を撮影",
                "家族・社会科見学でも人気のスポット",
                "見学終了前の記念コーナー",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.8, line_size=10.3,
            badge="撮影", badge_fill=ROSE_EDGE,
        ),
        box(
            552, 364, 366, 102,
            "見学時の確認事項",
            [
                "安全上の理由で入館は４歳以上対象",
                "館内に売店なし・中学生以下保護者同伴",
                "２〜１０名はネット予約・１名や１１名以上は電話",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.8, line_size=10.1,
            badge="注意", badge_fill=GREEN_EDGE,
        ),
        f'<line x1="733" y1="188" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="328" y1="326" x2="328" y2="362" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="明治なるほどファクトリー守谷 見学順路図",
        subtitle="乳酸菌の学びとヨーグルト工程",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・受付"),
            (GOLD_LIGHT, GOLD, "映像紹介"),
            (TEAL, TEAL_EDGE, "乳酸菌学習"),
            (BLUE, BLUE_EDGE, "製造ライン"),
            (ROSE, ROSE_EDGE, "記念撮影"),
            (GREEN, GREEN_EDGE, "確認事項"),
        ],
        source_label="明治なるほどファクトリー守谷公式案内",
    )


def build_nikko_hanaichimonme_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 124, "屋外・\n季節", "#edf5ea"),
        box(
            148, 92, 260, 100,
            "屋外フラワーガーデン（別料金）",
            [
                "春：日光ビオラ園６万株",
                "夏秋：日光ダリア園４００種２千株",
                "※雨天時はぬかるみで休園あり",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.0, line_size=9.9,
            badge="季節花", badge_fill=GREEN_EDGE,
        ),
        box(
            426, 92, 254, 100,
            "いちごのハウス（要予約）",
            [
                "１２月中旬〜６月初旬・３０分食べ放題",
                "４品種のいちご狩り・別料金",
                "有機質肥料にこだわった栽培",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.2, line_size=9.9,
            badge="収穫", badge_fill=ROSE_EDGE,
        ),
        box(
            698, 92, 220, 100,
            "屋外すべり台コーナー",
            [
                "すべり台やブランコで遊べる",
                "親子連れに人気の屋外スペース",
                "花の合間の気分転換に最適",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.2, line_size=9.9,
            badge="遊具", badge_fill=TEAL_EDGE,
        ),

        floor_band(216, 128, "全天候\n大温室", "#f5eaf0"),
        box(
            148, 226, 466, 108,
            "ベゴニア大温室（長さ９０メートル×幅２０メートル）",
            [
                "通年満開の関東以北最大級ベゴニア園",
                "天井吊り鉢約８００鉢・ひな段常時３，０００鉢",
                "雨の日でも快適に鑑賞できる全天候型スペース",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.4, line_size=10.2,
            badge="通年満開", badge_fill=WARM_EDGE,
        ),
        box(
            634, 226, 284, 108,
            "飲食コーナー・宝石さがし",
            [
                "花の下で味わうベゴニアソフト等",
                "飲食は土日祝中心（時刻は公式確認）",
                "１回１５分の有料宝石さがし体験",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.0,
            badge="温室内", badge_fill=WARM_EDGE,
        ),

        floor_band(356, 124, "動物・\n売店帯", "#eef3f8"),
        box(
            148, 368, 260, 100,
            "ふれあいコーナー・トピアリー",
            [
                "うさぎ・モルモット・インコと交流",
                "マスコット「花いち」「もんめ」展示",
                "なでたりごはんあげの癒し体験",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.0, line_size=9.9,
            badge="動物", badge_fill=BLUE_EDGE,
        ),
        box(
            426, 368, 254, 100,
            "受付・おみやげ店",
            [
                "入園受付・地元名産品や花の雑貨",
                "９時〜１６時３０分・年中無休",
                "最終受付は１６時まで",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.0,
            badge="受付", badge_fill=SLATE_EDGE,
        ),
        box(
            698, 368, 220, 100,
            "花売店（駐車場横）",
            [
                "ベゴニア・ダリアの鉢植え販売",
                "季節のいちご・メロン等も直売",
                "お帰りの立ち寄りに便利",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.2, line_size=9.9,
            badge="直売", badge_fill=WATER_EDGE,
        ),
    ])
    return svg_shell(
        title="日光花いちもんめ 園内エリア概念図",
        subtitle="大温室・季節の花園・体験",
        body=body,
        legend=[
            (GOLD_LIGHT, GOLD, "大温室"),
            (GREEN, GREEN_EDGE, "屋外花園"),
            (ROSE, ROSE_EDGE, "いちご狩り"),
            (WARM, WARM_EDGE, "飲食・体験"),
            (BLUE, BLUE_EDGE, "ふれあい"),
            (SLATE, SLATE_EDGE, "受付・売店"),
        ],
        source_label="日光花いちもんめ 公式施設案内",
    )


def build_takasaki_youth_science_center_svg() -> str:
    body = "\n  ".join([
        floor_band(80, 132, "２階\n天文・\n映像", "#eef3f8"),
        box(
            148, 92, 466, 108,
            "プラネタリウム（直径２１メートル・水平式）",
            [
                "星空と全天周映像・小学４年生学習投映も実施",
                "一般３２０円・中学生以下と６５歳以上無料",
                "※投映中の撮影・途中入場・再入場は不可",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.2,
            badge="天文", badge_fill=BLUE_EDGE,
        ),
        box(
            634, 92, 284, 108,
            "サイエンスシアター（４０席）",
            [
                "大型スクリーンで科学や昆虫・昔ばなし",
                "高画質な映像で科学の魅力を上映",
                "ゆったり鑑賞できる映像空間",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.6, line_size=10.1,
            badge="映像", badge_fill=WATER_EDGE,
        ),

        floor_band(224, 132, "２階\n科学\n展示", "#edf5ea"),
        box(
            148, 236, 250, 108,
            "常設科学展示（入館無料）",
            [
                "ロボット・電気とエネルギー",
                "鏡のいろいろ・音などを体験",
                "見て触れて原理を楽しく学習",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.4, line_size=10.1,
            badge="無料", badge_fill=TEAL_EDGE,
        ),
        box(
            418, 236, 240, 108,
            "特別展示・企画展コーナー",
            [
                "季節ごとの企画展や巡回展示",
                "遊びと学びを広げる特集展示",
                "※撮影可否は展示ごとに確認",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.2, line_size=10.0,
            badge="企画展", badge_fill=ROSE_EDGE,
        ),
        box(
            678, 236, 240, 108,
            "教室・ワークショップ等",
            [
                "工作会や各種科学教室を開催",
                "男女トイレ・授乳室にベビーシート",
                "科学への関心と研究心を育成",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.2, line_size=10.0,
            badge="体験", badge_fill=GREEN_EDGE,
        ),

        floor_band(368, 112, "１階\n共用\n入口", "#f1f5f9"),
        box(
            148, 380, 770, 88,
            "１階 正面玄関・エレベーター（高崎市文化会館と併設）",
            [
                "建物１階は文化会館・正面エレベーターで２階科学館へ車いす・ベビーカーのまま移動可",
                "入口左に障害者用トイレ・車いす貸出あり・館内に飲食スペースなし",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=13.0, line_size=10.4,
            badge="入口", badge_fill=SLATE_EDGE,
        ),
        f'<line x1="533" y1="380" x2="533" y2="346" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="高崎市少年科学館 階層・展示構成概念図",
        subtitle="２階科学館・１階共用入口",
        body=body,
        legend=[
            (BLUE, BLUE_EDGE, "プラネタリウム"),
            (WATER, WATER_EDGE, "映像シアター"),
            (TEAL, TEAL_EDGE, "常設科学展示"),
            (ROSE, ROSE_EDGE, "特別・企画展"),
            (GREEN, GREEN_EDGE, "教室・設備"),
            (SLATE, SLATE_EDGE, "１階共用入口"),
        ],
        source_label="高崎市少年科学館 公式案内",
    )


def build_tambara_lavender_park_svg() -> str:
    body = "\n  ".join([
        floor_band(78, 146, "山頂\n高原帯", "#f5eaf0"),
        box(
            148, 88, 266, 126,
            "ハイランドガーデン",
            [
                "約５万株（標高１，３００メートル）",
                "早・中・遅咲き品種が連続開花",
                "見頃７月中旬〜８月中旬・摘み取り可",
                "アナベル・ひまわりも鑑賞",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.6, line_size=9.9,
            badge="高原花畑", badge_fill=ROSE_EDGE,
        ),
        box(
            432, 88, 238, 126,
            "カフェ・レストハウス",
            [
                "ラベンダーソフトが名物",
                "ラベンダーラーメン等を提供",
                "レストラン・休憩スペース",
                "授乳室・おむつ替え完備",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=9.9,
            badge="飲食休憩", badge_fill=WARM_EDGE,
        ),
        box(
            688, 88, 230, 126,
            "たんばランド・ドッグラン",
            [
                "トランポリン・アスレチック",
                "子どもがのびのび遊べる広場",
                "愛犬と楽しめるドッグラン",
                "リードを外して利用可能",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.0, line_size=9.9,
            badge="遊び", badge_fill=GREEN_EDGE,
        ),

        floor_band(234, 114, "中腹\n移動帯", "#e9f3f8"),
        box(
            148, 244, 372, 94,
            "夏山リフト（全長７００メートル・約１０分）",
            [
                "エントランスから山頂エリアへ空中散歩",
                "片道６００円・未就学児無料・上り下り運行",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.6, line_size=10.2,
            badge="リフト", badge_fill=WATER_EDGE,
        ),
        box(
            546, 244, 372, 94,
            "舗装遊歩道・花畑散策コース",
            [
                "帰りの散策や徒歩移動も楽しめる",
                "ベビーカー対応・園内一周約１．５〜２時間",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.2,
            badge="散策", badge_fill=TEAL_EDGE,
        ),
        f'<line x1="334" y1="368" x2="334" y2="340" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="334" y1="244" x2="334" y2="216" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="732" y1="214" x2="732" y2="242" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="732" y1="338" x2="732" y2="368" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',

        floor_band(360, 120, "山麓\n入口帯", "#f1f5f9"),
        box(
            148, 370, 412, 98,
            "エントランスエリア・チケット売場",
            [
                "夏季限定営業・８時３０分〜１７時（最終１５時４５分）",
                "お土産ショップ・多目的トイレ・授乳室・貸出傘",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.2,
            badge="入口", badge_fill=SLATE_EDGE,
        ),
        box(
            584, 370, 334, 98,
            "無料駐車場（２，０００台収容）",
            [
                "普通車・大型バスとも駐車無料",
                "関越道沼田インターから車で約３０分",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.2,
            badge="駐車場", badge_fill=BLUE_EDGE,
        ),
    ])
    return svg_shell(
        title="たんばらラベンダーパーク 園内斜面概念図",
        subtitle="山頂・中腹リフト・山麓入口",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "ラベンダー畑"),
            (WARM, WARM_EDGE, "カフェ・休憩"),
            (GREEN, GREEN_EDGE, "遊具・犬広場"),
            (WATER, WATER_EDGE, "夏山リフト"),
            (TEAL, TEAL_EDGE, "散策遊歩道"),
            (SLATE, SLATE_EDGE, "入口・駐車場"),
        ],
        source_label="たんばらラベンダーパーク公式案内",
    )


def main() -> None:
    gnd.VERIFIED_AT = VERIFIED_AT

    targets = [
        (
            "tokyo",
            "kodaira-suzuki-site-museum",
            build_kodaira_suzuki_site_museum_svg(),
            {
                "diagrams": [
                    {
                        "title": "展示構成概念図（旧石器・時代別・史跡）",
                        "src": "assets/diagrams/tokyo/kodaira-suzuki-site-museum/overview.svg",
                        "alt": "小平市鈴木遺跡資料館の入口案内、国史跡鈴木遺跡の概要、12枚の文化層と地層標本、旧石器と黒曜石の現物展示、礫群の遺構標本、市内の縄文・平安・江戸時代展示、史跡ガイダンスの構成を示した純日本語の概念図",
                        "caption": "小平市公式サイトの鈴木遺跡・資料館案内をもとに展示構成を整理した概念図です。最新の展示替・開館情報は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（小平市公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.city.kodaira.tokyo.jp/kurashi/001/001374.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.city.kodaira.tokyo.jp/kurashi/001/001374.html",
                    "zones": [
                        {"label": "入口・案内コーナー", "summary": "入館無料。水・土・日・祝の10:00〜16:00開館（年末年始休館・団体は休館日も事前相談可）"},
                        {"label": "国史跡「鈴木遺跡」概要", "summary": "1974年発見・2021年国史跡指定。石神井川源流部の後期旧石器時代遺跡"},
                        {"label": "12枚の文化層・旧石器・礫群展示", "summary": "約3万8千〜1万6千年前の石器や黒曜石、料理に使った焼けた石の礫群標本を展示"},
                        {"label": "時代別展示・史跡ガイダンス", "summary": "小平市内出土の縄文・平安・江戸時代の遺構遺物と発掘調査・保存活用の歩みを解説"},
                    ],
                    "note": "概念図です。展示替えや臨時休館・団体見学相談は小平市公式ページをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.city.kodaira.tokyo.jp/kurashi/001/001374.html",
                        "https://www.city.kodaira.tokyo.jp/kurashi/072/072847.html",
                    ],
                },
                "search_keywords": ["鈴木遺跡", "旧石器時代", "国史跡", "礫群", "黒曜石", "12枚の文化層", "小平"],
            },
        ),
        (
            "saitama",
            "saitama-flower-green-center",
            build_saitama_flower_green_center_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内概念図（県道を挟む西園・東園構成）",
                        "src": "assets/diagrams/saitama/saitama-flower-green-center/overview.svg",
                        "alt": "埼玉県花と緑の振興センターの県道吉場安行東京線を挟んだ西園エリア（事務所・展示植栽・駐車場）と東園エリア（ツバキ・サザンカ花木区画・芝生広場・駐車場）の構成を示した純日本語の概念図",
                        "caption": "公式園内マップ案内をもとに県道を挟む西園と東園の構成を整理した概念図です。最新の開花状況や区画配置は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（埼玉県公式園内案内をもとに構成した概念図）",
                        "official_map_url": "https://www.pref.saitama.lg.jp/hana-midori/kengaku/ennaijoho/hanamidori-goannai-map.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.pref.saitama.lg.jp/hana-midori/kengaku/ennaijoho/hanamidori-goannai-map.html",
                    "zones": [
                        {"label": "花植木展示園概要", "summary": "入園無料。約4,600本・約2,000品種の花木や鑑賞用樹木を展示"},
                        {"label": "西園エリア", "summary": "職員駐在の事務所（受付記帳・赤ちゃんの駅・自販機）、住宅向け樹木・紅葉植栽、西園駐車場"},
                        {"label": "東園エリア", "summary": "ツバキ・サザンカ・バラ等の花木区画、芝生広場、オーストラリア植物区画、東園駐車場・駐輪場"},
                    ],
                    "note": "概念図です。開園時間（季節変動）や電気工事等の臨時休園日は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.pref.saitama.lg.jp/hana-midori/",
                        "https://www.pref.saitama.lg.jp/hana-midori/kengaku/ennaijoho/hanamidori-goannai-map.html",
                        "https://www.pref.saitama.lg.jp/hana-midori/kengaku/tyuusyajyo.html",
                    ],
                },
                "search_keywords": ["花と緑の振興センター", "安行", "西園", "東園", "ツバキ", "サザンカ", "無料植物園"],
            },
        ),
        (
            "saitama",
            "meiji-naruhodo-factory-sakado",
            build_meiji_sakado_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学順路概念図（カカオ学習と製造ライン）",
                        "src": "assets/diagrams/saitama/meiji-naruhodo-factory-sakado/overview.svg",
                        "alt": "明治なるほどファクトリー坂戸の受付・安全案内、モノづくり紹介シアター、カカオ農園イメージ見学通路、板チョコ世界観の見学通路、アポロ見学ライン、見学時の確認事項を順路矢印で結んだ純日本語の概念図",
                        "caption": "公式見学会案内をもとに見学の流れを整理した概念図です。予約枠・休館日・来場方法制限は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（明治公式工場見学案内をもとに構成した概念図）",
                        "official_map_url": "https://www.meiji.co.jp/learned/factory/sakado/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.meiji.co.jp/learned/factory/sakado/",
                    "zones": [
                        {"label": "受付・モノづくり紹介シアター", "summary": "無料・完全予約制（所要約80分）。原料研究や品質管理へのこだわりを映像紹介"},
                        {"label": "カカオ農園イメージ見学通路", "summary": "カカオ豆の現物観察、カカオマスの香り体験、歴史・栄養を学習"},
                        {"label": "板チョコ世界観の見学通路", "summary": "ミルクチョコレートやツインクルチョコレートの製造ラインを間近に見学"},
                        {"label": "アポロ見学ライン", "summary": "月面・宇宙探検の世界観演出でアポロの製造工程を見学"},
                    ],
                    "note": "概念図です。車・バイク・自転車来場不可、土日休館等の条件は必ず公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.meiji.co.jp/learned/factory/sakado/",
                        "https://www.meiji.co.jp/learned/factory/sakado/visit.html",
                    ],
                },
                "search_keywords": ["明治なるほどファクトリー坂戸", "カカオ", "アポロ", "ミルクチョコレート", "ツインクル", "工場見学"],
            },
        ),
        (
            "saitama",
            "nakamuraya-chukaman-museum",
            build_nakamuraya_chukaman_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学順路概念図（公式4ゾーン・試食・売店）",
                        "src": "assets/diagrams/saitama/nakamuraya-chukaman-museum/overview.svg",
                        "alt": "新宿中村屋 中華まんミュージアムの吹き抜けエントランス、第1ゾーンのシアター、第2ゾーンの約400メートル工場見学、第3ゾーンのおいしさゾーン、第4ゾーンのキッチン試食、ショップ・利用案内を順路で結んだ純日本語の概念図",
                        "caption": "公式プレスリリース・施設案内をもとに4ゾーン構成と順路を整理した概念図です。夏期休業期間や予約再開日は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（新宿中村屋公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.nakamuraya.co.jp/factory/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.nakamuraya.co.jp/factory/",
                    "zones": [
                        {"label": "エントランス・第1ゾーン（シアター）", "summary": "巨大中華まんオブジェで記念撮影後、ニックとアンの映像で歴史を学習"},
                        {"label": "第2ゾーン（工場見学・約400m）", "summary": "具材・生地づくり・包餡・発酵・蒸し・包装・検査をガラス越しに見学"},
                        {"label": "第3ゾーン（おいしさゾーン）", "summary": "具材パズルや手包み体感ゲーム、オリジナル中華まん壁面メディアアート"},
                        {"label": "第4ゾーン（キッチン）・ショップ", "summary": "武蔵工場製の出来立て肉まん試食と限定グッズ販売"},
                    ],
                    "note": "概念図です。季節休業（例年4月中旬〜8月中旬予定）や対象年齢条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.nakamuraya.co.jp/factory/",
                        "https://www.nakamuraya.co.jp/company/pdf/info_20190114.pdf",
                    ],
                },
                "search_keywords": ["中華まんミュージアム", "新宿中村屋", "武蔵工場", "肉まん試食", "おいしさゾーン", "入間"],
            },
        ),
        (
            "chiba",
            "glicopia-chiba",
            build_glicopia_chiba_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学コース概念図（展示・製造・試食・体験）",
                        "src": "assets/diagrams/chiba/glicopia-chiba/overview.svg",
                        "alt": "グリコピア 千葉のシアタールーム、フォトスポット、クリーンルーム、巨大冷凍庫体験、パピコ製造ライン、セブンティーン＆パピコ包装ライン、パピコ試食、グリコキッチン有料体験、グリコショップを順路で結んだ純日本語の概念図",
                        "caption": "公式展示・体験コーナー案内をもとに順路構成を整理した概念図です。休館日・貸切日・生産ライン停止予定は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（江崎グリコ公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.glico.com/jp/enjoy/experience/glicopia/chiba/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.glico.com/jp/enjoy/experience/glicopia/chiba/",
                    "zones": [
                        {"label": "シアター・フォト・クリーンルーム", "summary": "200インチ映像、高さ5m巨大ランナー、エアーシャワー体験"},
                        {"label": "巨大冷凍庫・製造ライン見学", "summary": "冷凍庫疑似体験（回避通路あり）、パピコ・セブンティーンアイスの注入・包装見学"},
                        {"label": "試食・グリコキッチン（有料）", "summary": "パピコ1本試食。見学後に有料のアイスクリーム手作り体験あり（約40〜50分）"},
                        {"label": "グリコショップ（売店）", "summary": "お土産・お菓子の購入コーナー。遅い回は見学前購入を推奨"},
                    ],
                    "note": "概念図です。完全予約制（ネット予約はGlicoメンバーズ登録必須）・休館日は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.glico.com/jp/enjoy/experience/glicopia/chiba/",
                    ],
                },
                "search_keywords": ["グリコピア千葉", "パピコ", "セブンティーンアイス", "巨大冷凍庫", "グリコキッチン", "野田"],
            },
        ),
        (
            "chiba",
            "megmilk-noda-factory",
            build_megmilk_noda_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学順路概念図（製造ラインと牛乳試飲）",
                        "src": "assets/diagrams/chiba/megmilk-noda-factory/overview.svg",
                        "alt": "雪印メグミルク 野田工場の守衛所受付、工場概要説明、牛乳・飲料の紙パック製造ライン、フルーツヨーグルト等の製造工程、牛乳の試飲コーナー、階段や売店なし等の主な注意点を示した純日本語の概念図",
                        "caption": "公式工場見学案内をもとに見学の流れと主な注意点を整理した概念図です。予約枠・稼働状況・休館日は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（雪印メグミルク公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.meg-snow.com/fun/factory/noda/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.meg-snow.com/fun/factory/noda/",
                    "zones": [
                        {"label": "守衛所受付・概要説明", "summary": "完全予約制・開始10分前集合。検温・確認書記入後、自動化工場の概要説明"},
                        {"label": "牛乳・ヨーグルト製造ライン", "summary": "紙パック牛乳・飲料やフルーツヨーグルト等の充填・包装工程を見学"},
                        {"label": "試飲コーナー・注意点", "summary": "牛乳試飲あり（所要約80分・無料）。階段100段以上・売店やレストランなし・ベビーカー不可"},
                    ],
                    "note": "概念図です。15:15の回は団体のみ受付、水・土・祝日休館など最新条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.meg-snow.com/fun/factory/noda/",
                    ],
                },
                "search_keywords": ["雪印メグミルク", "野田工場", "牛乳試飲", "フルーツヨーグルト", "自動化工場"],
            },
        ),
        (
            "chiba",
            "hachimitsu-koubou",
            build_hachimitsu_koubou_svg(),
            {
                "diagrams": [
                    {
                        "title": "体験順路概念図（養蜂・採蜜・醸造・試食）",
                        "src": "assets/diagrams/chiba/hachimitsu-koubou/overview.svg",
                        "alt": "はちみつとミードのはちみつ工房の店内集合場所、ミツバチ見学と養蜂解説、採蜜とはちみつ瓶詰め工程、ミード専門醸造所、はちみつ試食とミード試飲、直売ショップとソフトクリームの構成を示した純日本語の概念図",
                        "caption": "公式ページおよび君津市公式観光情報をもとに体験ツアーの構成を整理した概念図です。ツアー時間・営業日は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（はちみつ工房・君津市公式案内をもとに構成した概念図）",
                        "official_map_url": "https://hachimitsu-koubou.com/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://hachimitsu-koubou.com/",
                    "zones": [
                        {"label": "店内集合場所・ミツバチ観察", "summary": "1〜14名は予約不要・無料で参加可能。養蜂家がミツバチの生態を紹介"},
                        {"label": "採蜜・ミード醸造工程", "summary": "純粋はちみつの採蜜・瓶詰めや、はちみつ酒「ミード」の専門醸造所を見学"},
                        {"label": "試食・試飲・直売ショップ", "summary": "搾りたてはちみつ試食やミード試飲、名物はちみつソフト、館内撮影自由"},
                    ],
                    "note": "概念図です。個人向けツアースケジュールは2週間ごとに変動するため公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://hachimitsu-koubou.com/",
                        "https://www.city.kimitsu.lg.jp/site/kanko/40802.html",
                        "https://shop.hachimitsu-koubou.com/pages/about-factory",
                    ],
                },
                "search_keywords": ["はちみつ工房", "ミード", "採蜜体験", "養蜂", "君津", "はちみつソフト"],
            },
        ),
        (
            "ibaraki",
            "meiji-naruhodo-factory-moriya",
            build_meiji_moriya_svg(),
            {
                "diagrams": [
                    {
                        "title": "見学順路概念図（乳酸菌学習と製造ライン）",
                        "src": "assets/diagrams/ibaraki/meiji-naruhodo-factory-moriya/overview.svg",
                        "alt": "明治なるほどファクトリー守谷の施設入口・受付案内、モノづくり紹介シアター、乳酸菌の働き・研究コーナー、4面マルチスクリーンとヨーグルト製造ライン、ブルガリアヨーグルト記念撮影、見学時の確認事項を順路で結んだ純日本語の概念図",
                        "caption": "公式見学会案内をもとに見学の流れを整理した概念図です。対象年齢（4歳以上）・予約枠・売店なし等の条件は公式サイトをご確認ください。",
                        "kind": "tour_route",
                        "credit": "Ban.Tai Education Design 作成（明治公式工場見学案内をもとに構成した概念図）",
                        "official_map_url": "https://www.meiji.co.jp/learned/factory/moriya/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.meiji.co.jp/learned/factory/moriya/",
                    "zones": [
                        {"label": "施設入口・紹介シアター", "summary": "無料・完全予約制（所要70分・15分前入館）。原料や品質管理を映像紹介"},
                        {"label": "乳酸菌研究・4面マルチスクリーン", "summary": "乳酸菌の働きを学び、CGと実写の大画面映像と合わせて製造ラインを見学"},
                        {"label": "記念撮影・確認事項", "summary": "ブルガリアヨーグルトのフォトスポット。4歳未満は入場不可・館内売店なし"},
                    ],
                    "note": "概念図です。1名・11名以上は電話予約、2〜10名はWEB予約など最新条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.meiji.co.jp/learned/factory/moriya/",
                        "https://www.meiji.co.jp/learned/factory/moriya/visit.html",
                    ],
                },
                "search_keywords": ["明治なるほどファクトリー守谷", "乳酸菌", "ブルガリアヨーグルト", "プロビオ", "4面マルチスクリーン"],
            },
        ),
        (
            "tochigi",
            "nikko-hanaichimonme",
            build_nikko_hanaichimonme_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（大温室・花園・体験）",
                        "src": "assets/diagrams/tochigi/nikko-hanaichimonme/overview.svg",
                        "alt": "日光花いちもんめの屋外フラワーガーデン（ビオラ園・ダリア園）、いちごのハウス、屋外すべり台コーナー、長さ90メートルのベゴニア大温室、温室内飲食コーナーと宝石さがし、ふれあいコーナー、受付おみやげ店、花売店の構成を示した純日本語の概念図",
                        "caption": "公式施設案内をもとに屋外季節エリア・全天候型大温室・ふれあい売店の構成を整理した概念図です。別料金や季節営業は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（日光花いちもんめ公式施設案内をもとに構成した概念図）",
                        "official_map_url": "https://nikko-hanaichimonme.jp/facility",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://nikko-hanaichimonme.jp/facility",
                    "zones": [
                        {"label": "ベゴニア大温室（全天候型）", "summary": "長さ90m×幅20mの大温室。通年で球根ベゴニアの吊り鉢約800鉢・ひな段3,000鉢を展示"},
                        {"label": "屋外フラワーガーデン・遊具", "summary": "春は日光ビオラ園（6万株）、夏秋は日光ダリア園（400種2,000株）。別料金・すべり台併設"},
                        {"label": "いちごのハウス（季節・要予約）", "summary": "12月中旬〜6月初旬の30分食べ放題（4品種・別料金）"},
                        {"label": "ふれあい・飲食・宝石さがし・売店", "summary": "うさぎ・モルモット・インコとのふれあい、ベゴニアソフト、花売店・おみやげ店"},
                    ],
                    "note": "概念図です。屋外花園やいちご狩りの開催期間・別料金、飲食営業時間等は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://nikko-hanaichimonme.jp/",
                        "https://nikko-hanaichimonme.jp/facility",
                    ],
                },
                "search_keywords": ["日光花いちもんめ", "ベゴニア", "ダリア園", "ビオラ園", "いちご狩り", "ふれあいコーナー", "宝石さがし"],
            },
        ),
        (
            "gunma",
            "takasaki-youth-science-center",
            build_takasaki_youth_science_center_svg(),
            {
                "diagrams": [
                    {
                        "title": "階層・展示構成概念図（2階科学館・1階共用）",
                        "src": "assets/diagrams/gunma/takasaki-youth-science-center/overview.svg",
                        "alt": "高崎市少年科学館の2階にある直径21メートル水平式プラネタリウム、40席サイエンスシアター、無料常設科学展示、特別展示・企画展、教室・ワークショップ、および1階の高崎市文化会館併設正面玄関・エレベーターを示した純日本語の概念図",
                        "caption": "公式サイトの展示・プラネタリウム・よくある質問案内をもとに階層構成を整理した概念図です。番組スケジュール等は公式サイトをご確認ください。",
                        "kind": "floor_plan",
                        "credit": "Ban.Tai Education Design 作成（高崎市少年科学館公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.takasaki-foundation.or.jp/t-kagakukan/exhibit.php",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.takasaki-foundation.or.jp/t-kagakukan/exhibit.php",
                    "zones": [
                        {"label": "2階 プラネタリウム・シアター", "summary": "直径21m水平式ドーム（一般320円、中学生以下・65歳以上無料）。40席サイエンスシアター併設"},
                        {"label": "2階 常設・特別科学展示", "summary": "入館無料。ロボット・電気・鏡・音の体験展示や季節ごとの企画展・巡回展示を開催"},
                        {"label": "2階 教室・授乳室設備", "summary": "科学教室・工作会を実施。男女トイレ・授乳室にベビーシート完備"},
                        {"label": "1階 共用入口・エレベーター", "summary": "高崎市文化会館と同建物。正面エレベーターで2階へ移動可、館内飲食スペースなし"},
                    ],
                    "note": "概念図です。プラネタリウム投映時間や企画展内容・撮影可否は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.takasaki-foundation.or.jp/t-kagakukan/",
                        "https://www.takasaki-foundation.or.jp/t-kagakukan/exhibit.php",
                        "https://www.takasaki-foundation.or.jp/t-kagakukan/planet.php",
                        "https://www.takasaki-foundation.or.jp/t-kagakukan/news-detail.php?sid=35&id=19",
                    ],
                },
                "search_keywords": ["高崎市少年科学館", "プラネタリウム", "サイエンスシアター", "文化会館", "無料展示", "高崎"],
            },
        ),
        (
            "gunma",
            "tambara-lavender-park",
            build_tambara_lavender_park_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内斜面概念図（山頂・リフト・山麓入口）",
                        "src": "assets/diagrams/gunma/tambara-lavender-park/overview.svg",
                        "alt": "たんばらラベンダーパークの標高約1300メートル山頂ハイランドガーデン、カフェ・レストハウス、たんばランド・ドッグラン、中腹の夏山リフトと舗装遊歩道、山麓エントランスエリアと2000台無料駐車場の構成を示した純日本語の概念図",
                        "caption": "公式の営業案内・モデルコース・FAQをもとに斜面3層構成を整理した概念図です。夏季限定営業期間やリフト運行は公式サイトをご確認ください。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（たんばらラベンダーパーク公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.tambara.co.jp/lavenderpark/info/map.php",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.tambara.co.jp/lavenderpark/info/map.php",
                    "zones": [
                        {"label": "山頂ハイランドエリア（標高約1,300m）", "summary": "約5万株のラベンダー畑、ウッドランドカフェ・レストハウス、たんばランド、ドッグラン"},
                        {"label": "中腹 夏山リフト・舗装遊歩道", "summary": "全長700m・約10分のリフト（片道600円）とベビーカー対応の舗装遊歩道"},
                        {"label": "山麓エントランスエリア", "summary": "チケット売場、お土産ショップ、多目的トイレ、授乳室、無料貸出傘、2,000台無料駐車場"},
                    ],
                    "note": "概念図です。例年6月下旬〜8月下旬の夏季限定営業（冬季はスキー場）のため最新日程は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.tambara.co.jp/lavenderpark/",
                        "https://www.tambara.co.jp/lavenderpark/info/",
                        "https://www.tambara.co.jp/lavenderpark/lp/family.php",
                        "https://www.tambara.co.jp/lavenderpark/faq/",
                    ],
                },
                "search_keywords": ["たんばらラベンダーパーク", "玉原高原", "夏山リフト", "ハイランドガーデン", "たんばランド", "ドッグラン", "沼田"],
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
