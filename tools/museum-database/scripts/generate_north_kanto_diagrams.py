#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
北関東3県（茨城県・栃木県・群馬県）の主要6施設の純日本語SVG構成図・配置図と
各県の diagrams_registry.json を生成するスクリプト。

方針:
- 一次情報（各施設の公式フロアマップ・館内案内）に基づく概念構成図のみを描画する
- SVG内の <text> / <tspan> に英字 [A-Za-z] を一切含めない（GEMINI.md ルール遵守）
- viewBox="0 0 960 560" の統一規格で Ban.Tai デザイン（濃紺・金・和紙調背景）に揃える
"""

from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
VERIFIED_AT = "2026-12-25"
FONT = "Noto Sans JP, Hiragino Kaku Gothic ProN, Yu Gothic, Meiryo, sans-serif"
SERIF = "Noto Serif JP, Hiragino Mincho ProN, Yu Mincho, serif"

FOOTER_DISCLAIMER = "※概念図です。最新配置は公式フロアマップをご確認ください。"

NAVY = "#132642"
NAVY_SOFT = "#233f6b"
GOLD = "#c9a66a"
GOLD_LIGHT = "#fbf6e3"
PAPER = "#faf8f3"
PAPER_EDGE = "#d7ccb8"
SUB = "#4a5568"
WATER = "#cfe5f5"
WATER_EDGE = "#5a90b8"
GREEN = "#e1f0dc"
GREEN_EDGE = "#5b8d47"
WARM = "#f8ead6"
WARM_EDGE = "#b98544"
BLUE = "#e3eef8"
BLUE_EDGE = "#3b6fa0"
ROSE = "#f4e5ec"
ROSE_EDGE = "#964d6d"
SLATE = "#e9edf3"
SLATE_EDGE = "#61728a"
TEAL = "#dcf0ed"
TEAL_EDGE = "#2f7d73"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def svg_shell(title: str, subtitle: str, body: str, legend: list[tuple[str, str, str]], source_label: str) -> str:
    legend_parts = []
    lx = 30
    for fill, stroke, label in legend:
        legend_parts.append(
            f'<rect x="{lx}" y="505" width="14" height="14" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        )
        legend_parts.append(
            f'<text x="{lx + 20}" y="516.5" font-size="11.5" fill="{SUB}" font-family="{FONT}">{esc(label)}</text>'
        )
        lx += 24 + int(sum(12.2 if ord(c) > 127 else 7.2 for c in label)) + 20

    sub_w = max(140, int(sum(13.5 if ord(c) > 127 else 8.2 for c in subtitle)) + 28)
    sub_x = 932 - sub_w

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 560" width="960" height="560" role="img" aria-label="{esc(title)} {esc(subtitle)}">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{NAVY_SOFT}"/>
    </marker>
    <style>
      .t-head {{ font-family: {SERIF}; font-weight: 700; }}
      .t-ui {{ font-family: {FONT}; }}
    </style>
  </defs>
  <rect x="0" y="0" width="960" height="560" fill="{PAPER}"/>
  <rect x="0.75" y="0.75" width="958.5" height="558.5" fill="none" stroke="{PAPER_EDGE}" stroke-width="1.5"/>

  <rect x="0" y="0" width="960" height="66" fill="{NAVY}"/>
  <rect x="0" y="66" width="960" height="4" fill="{GOLD}"/>
  <text class="t-head" x="28" y="42" font-size="22" fill="#ffffff">{esc(title)}</text>
  <rect x="{sub_x}" y="19" width="{sub_w}" height="30" rx="15" fill="#20385e" stroke="{GOLD}" stroke-width="1.2"/>
  <text class="t-ui" x="{sub_x + sub_w / 2:.1f}" y="38.5" text-anchor="middle" font-size="13" font-weight="700" fill="#f3e09f">{esc(subtitle)}</text>

  {body}

  <line x1="28" y1="498" x2="932" y2="498" stroke="{PAPER_EDGE}" stroke-width="1"/>
  {"".join(legend_parts)}

  <rect x="1" y="528" width="958" height="31" fill="#efeae0"/>
  <text class="t-ui" x="28" y="548" font-size="10.5" fill="#4f483b">{esc(FOOTER_DISCLAIMER)}</text>
  <text class="t-ui" x="932" y="548" text-anchor="end" font-size="10.2" fill="#5e5648">出典：{esc(source_label)}（確認：{VERIFIED_AT.replace("-", "年", 1).replace("-", "月", 1)}日）</text>
</svg>
'''


def box(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: list[str] | None = None,
    fill: str = "#ffffff",
    stroke: str = NAVY_SOFT,
    title_color: str = NAVY,
    title_size: float = 13.5,
    line_size: float = 11.0,
    rx: float = 8,
    sw: float = 1.6,
    dash: str = "",
    badge: str = "",
    badge_fill: str = NAVY,
) -> str:
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'
    ]
    cx = x + w / 2
    lines = lines or []
    total_h = title_size + (len(lines) * (line_size + 4.5) + 4 if lines else 0)
    ty = y + (h - total_h) / 2 + title_size - 1
    if badge:
        bw = max(34, len(badge) * 11.5 + 14)
        parts.append(f'<rect x="{x + 8}" y="{y + 7}" width="{bw}" height="20" rx="10" fill="{badge_fill}"/>')
        parts.append(
            f'<text class="t-ui" x="{x + 8 + bw / 2:.1f}" y="{y + 21}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">{esc(badge)}</text>'
        )
        ty = max(ty, y + 46)
    parts.append(
        f'<text class="t-ui" x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="{title_size}" font-weight="700" fill="{title_color}">{esc(title)}</text>'
    )
    ly = ty + line_size + 5.5
    for ln in lines:
        parts.append(
            f'<text class="t-ui" x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{line_size}" fill="{SUB}">{esc(ln)}</text>'
        )
        ly += line_size + 4.5
    return "\n  ".join(parts)


def floor_band(y: float, h: float, label: str, fill: str = "#f3f1ea") -> str:
    parts = [ln.strip() for ln in label.split("\n") if ln.strip()]
    if len(parts) <= 1:
        text_el = f'<text class="t-ui" x="84" y="{y + h / 2 + 5:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#f3e09f">{esc(label)}</text>'
    else:
        line_h = 16.5
        start_y = y + h / 2 - ((len(parts) - 1) * line_h) / 2 + 4.5
        tspans = "".join(
            f'<tspan x="84" y="{start_y + i * line_h:.1f}">{esc(part)}</tspan>'
            for i, part in enumerate(parts)
        )
        text_el = f'<text class="t-ui" text-anchor="middle" font-size="12.5" font-weight="700" fill="#f3e09f">{tspans}</text>'
    return f'''<rect x="28" y="{y}" width="904" height="{h}" rx="10" fill="{fill}" stroke="{PAPER_EDGE}" stroke-width="1.2"/>
  <rect x="38" y="{y + 10}" width="92" height="{h - 20}" rx="8" fill="{NAVY}"/>
  {text_el}'''


def note_strip(x: float, y: float, w: float, h: float, text: str) -> str:
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.2"/>
  <text class="t-ui" x="{x + 12}" y="{y + h / 2 + 4.2:.1f}" font-size="11.2" fill="#5e430b">{esc(text)}</text>'''


def build_ibaraki_nature_museum() -> str:
    body = f'''
  {floor_band(84, 80, "屋上・3階")}
  {box(144, 96, 376, 56, "屋上展望エリア", ["菅生沼・筑波山・富士山を望む大型双眼鏡あり"], GREEN, GREEN_EDGE, "#2d5721", 13.0, 10.6)}
  {box(536, 96, 380, 56, "映像ホール（3階）", ["茨城県の自然に関する独自制作映画や講演会"], SLATE, SLATE_EDGE, "#344459", 13.0, 10.6)}

  {floor_band(174, 108, "本館・展示")}
  {box(144, 186, 248, 84, "第1〜2展示室（進化と地球）", ["宇宙の誕生・地球の生い立ち", "恐竜や太古の生命の標本展示"], BLUE, BLUE_EDGE, "#1e4b73", 12.8, 10.5, badge="展示", badge_fill=BLUE_EDGE)}
  {box(406, 186, 248, 84, "第3〜4展示室（自然と生命）", ["「自然のしくみ」「生命のしくみ」", "身近な環境と多様な生きものを学ぶ"], TEAL, TEAL_EDGE, "#1f5951", 12.8, 10.5, badge="展示", badge_fill=TEAL_EDGE)}
  {box(668, 186, 248, 84, "第5展示室・企画展示室", ["茨城の自然情報・トピックス", "季節ごとに多彩な企画展を開催"], ROSE, ROSE_EDGE, "#6a2745", 12.8, 10.5, badge="企画", badge_fill=ROSE_EDGE)}

  {floor_band(292, 82, "1階・学習")}
  {box(144, 304, 248, 58, "図書室・実験観察室", ["自然科学図書・映像ブース170本", "実験や観察を行う学習室"], BLUE, BLUE_EDGE, "#1e4b73", 12.6, 10.3)}
  {box(406, 304, 248, 58, "指導者相談室・受付", ["団体見学・学校下見の相談窓口", "博物館友の会・各種案内"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.3)}
  {box(668, 304, 248, 58, "レストラン・売店", ["レストラン「ル・サンク」", "鉱物・化石・展示解説書の売店"], WARM, WARM_EDGE, "#704d1f", 12.6, 10.3)}

  {floor_band(384, 70, "野外施設")}
  {box(144, 396, 510, 46, "15.8ヘクタールの野外フィールド", ["変化に富んだ雑木林や水辺を歩き、本館で学んだ自然を観察"], GREEN, GREEN_EDGE, "#2d5721", 12.6, 10.5)}
  {box(668, 396, 248, 46, "セミナーハウス（休憩・昼食）", ["お弁当持込・研修用の多目的施設"], WARM, WARM_EDGE, "#704d1f", 12.4, 10.2)}

  {note_strip(28, 464, 904, 28, "本館の屋内外・野外施設をあわせると半日〜1日コース。団体向け「効果的な利用について」も公式案内で公開されています。")}
'''
    return svg_shell(
        "ミュージアムパーク茨城県自然博物館",
        "本館・野外施設 構成図",
        body,
        [
            (BLUE, BLUE_EDGE, "常設展示・学習室"),
            (TEAL, TEAL_EDGE, "生態・環境展示"),
            (ROSE, ROSE_EDGE, "企画・特集展示"),
            (GREEN, GREEN_EDGE, "屋外自然・展望"),
            (WARM, WARM_EDGE, "飲食・売店・休憩"),
        ],
        "ミュージアムパーク茨城県自然博物館 公式館内・野外施設案内",
    )


def build_aquaworld_oarai() -> str:
    body = f'''
  {floor_band(84, 68, "6〜7階")}
  {box(144, 96, 376, 44, "6階 なごみの海ゾーン", ["落ち着いた水槽空間で海の生きものを観察"], WATER, WATER_EDGE, "#1e4b73", 12.8, 10.4)}
  {box(536, 96, 380, 44, "7階 展望フロア", ["太平洋を望む海側展望・陸側展望エリア"], GREEN, GREEN_EDGE, "#2d5721", 12.8, 10.4)}

  {floor_band(162, 92, "4〜5階")}
  {box(144, 174, 248, 68, "オーシャンシアター", ["イルカ・アシカのダイナミックな", "パフォーマンスを観覧"], ROSE, ROSE_EDGE, "#6a2745", 12.8, 10.4)}
  {box(406, 174, 248, 68, "つながる水辺・学びの海", ["タッチングプール・メダカの学校", "エトピリカ水槽前エリア"], TEAL, TEAL_EDGE, "#1f5951", 12.8, 10.4)}
  {box(668, 174, 248, 68, "4階 企画展示室", ["企画展示や催事を実施", "改修中は臨時休憩スペース"], WARM, WARM_EDGE, "#704d1f", 12.8, 10.4)}

  {floor_band(264, 92, "3階")}
  {box(144, 276, 248, 68, "出入口・大洗の生物", ["入館動線の起点・地元海域の魚類", "リラックスカフェ マーメイド"], BLUE, BLUE_EDGE, "#1e4b73", 12.8, 10.4)}
  {box(406, 276, 248, 68, "サメの海1・展示室", ["シャークダディズルームなど", "多彩なサメの生態を解説"], WATER, WATER_EDGE, "#1e4b73", 12.8, 10.4)}
  {box(668, 276, 248, 68, "屋外エリア（オーシャンテラス）", ["ペンギン・オットセイ・アシカ", "冬期は防疫措置で閉鎖の場合あり"], GREEN, GREEN_EDGE, "#2d5721", 12.4, 10.1)}

  {floor_band(366, 88, "2階")}
  {box(144, 378, 376, 64, "出会いの海の大水槽・オーシャンホール", ["大水槽を泳ぐ魚群や神秘の海ゾーン", "ペンギン水中観覧エリア"], WATER, WATER_EDGE, "#1e4b73", 13.0, 10.4)}
  {box(536, 378, 380, 64, "くらげ365・出口・売店", ["幻想的なクラゲ展示空間", "ショップ・再入館や出口動線"], TEAL, TEAL_EDGE, "#1f5951", 13.0, 10.4)}

  {note_strip(28, 464, 904, 28, "フードコートおよび多目的スペースは2026年11月1日〜2027年3月7日の改修工事で閉鎖（4階企画展示室に臨時休憩室）。")}
'''
    return svg_shell(
        "アクアワールド茨城県大洗水族館",
        "2〜7階 館内フロア構成図",
        body,
        [
            (WATER, WATER_EDGE, "主要水槽・海洋展示"),
            (TEAL, TEAL_EDGE, "体験・水辺・クラゲ"),
            (ROSE, ROSE_EDGE, "ショー会場"),
            (GREEN, GREEN_EDGE, "屋外・展望エリア"),
            (WARM, WARM_EDGE, "企画・休憩・飲食"),
        ],
        "アクアワールド茨城県大洗水族館 公式館内マップ",
    )


def build_tochigi_prefectural_museum() -> str:
    body = f'''
  {floor_band(84, 134, "2階\n展示室")}
  {box(144, 96, 290, 110, "展示室1（歴史・考古）", ["地質時代の栃木・太古の暮らし", "古墳文化と下野国・中世・江戸", "近代日本と栃木県・現代の軌跡"], ROSE, ROSE_EDGE, "#6a2745", 13.0, 10.6, badge="歴史", badge_fill=ROSE_EDGE)}
  {box(448, 96, 260, 110, "展示室2（自然系常設）", ["雑木林や水辺の生きもの", "岩石・鉱物・化石・菌類・植物", "自然系・人文系テーマ展示室"], GREEN, GREEN_EDGE, "#2d5721", 13.0, 10.6, badge="自然", badge_fill=GREEN_EDGE)}
  {box(722, 96, 194, 110, "企画展示室・レストラン", ["季節の特別企画展を開催", "休憩コーナー・館内レストラン"], WARM, WARM_EDGE, "#704d1f", 12.6, 10.4, badge="企画", badge_fill=WARM_EDGE)}

  {floor_band(230, 102, "スロープ\n展示")}
  {box(144, 244, 772, 74, "垂直分布をたどるスロープ展示（1階から2階へ）", ["落葉広葉樹林帯 → 常緑針葉樹林帯 → 高山帯の植生変化を歩いて体感"], TEAL, TEAL_EDGE, "#1f5951", 13.6, 11.2, badge="回遊", badge_fill=TEAL_EDGE)}

  {floor_band(344, 108, "1階\n入口・学習")}
  {box(144, 356, 250, 84, "エントランス・受付", ["栃木県中央公園に面する入口", "車いす貸出・総合案内"], BLUE, BLUE_EDGE, "#1e4b73", 13.0, 10.6)}
  {box(408, 356, 250, 84, "講堂・研修室", ["講座や解説会を開催する学習空間", "学校・団体利用の拠点"], SLATE, SLATE_EDGE, "#344459", 13.0, 10.6)}
  {box(672, 356, 244, 84, "売店・公園連絡", ["図録や記念品の販売", "中央公園の駐車場・散策路へ"], WARM, WARM_EDGE, "#704d1f", 13.0, 10.6)}

  {note_strip(28, 464, 904, 28, "個人使用の範囲で原則撮影可（一部人文系資料は保護のため不可）。持込飲食はレストラン前休憩スペースのみ利用可能です。")}
'''
    return svg_shell(
        "栃木県立博物館",
        "館内展示・スロープ構成図",
        body,
        [
            (BLUE, BLUE_EDGE, "入口・受付案内"),
            (TEAL, TEAL_EDGE, "スロープ自然展示"),
            (ROSE, ROSE_EDGE, "歴史・考古展示室"),
            (GREEN, GREEN_EDGE, "自然系常設展示"),
            (WARM, WARM_EDGE, "企画展・飲食・売店"),
        ],
        "栃木県立博物館 公式施設紹介",
    )


def build_tochigi_science_museum() -> str:
    body = f'''
  {floor_band(84, 86, "宇宙・\n観察")}
  {box(144, 96, 376, 62, "プラネタリウム", ["番組上映・星の世界を体験（別途観覧料）", "毎月第3日曜「家庭の日」は小人無料"], BLUE, BLUE_EDGE, "#1e4b73", 13.2, 10.5)}
  {box(536, 96, 380, 62, "天文台", ["天体観望会などを開催", "宇宙ゾーンの学びと連動"], SLATE, SLATE_EDGE, "#344459", 13.2, 10.5)}

  {floor_band(182, 160, "本館\n展示ゾーン")}
  {box(144, 194, 248, 66, "宇宙・地球・生命", ["宇宙や地球のしくみ、生命の多様性を", "体験装置とともに探求"], BLUE, BLUE_EDGE, "#1e4b73", 12.6, 10.3)}
  {box(406, 194, 248, 66, "くらし・環境・基本原理", ["身近な生活科学や環境問題、", "光・音・力のベーシックゾーン"], TEAL, TEAL_EDGE, "#1f5951", 12.6, 10.3)}
  {box(668, 194, 248, 66, "キッズゾーン・企画展", ["小さなお子さま向けの遊び空間", "季節ごとの企画展・工作活動"], ROSE, ROSE_EDGE, "#6a2745", 12.6, 10.3)}

  {box(144, 270, 376, 58, "サイエンスショー会場", ["実験や実演を通じて科学の楽しさを発見"], WARM, WARM_EDGE, "#704d1f", 12.8, 10.4)}
  {box(536, 270, 380, 58, "売店・多目的トイレ・休憩室", ["1階休憩室横・2階展示場にバリアフリートイレ整備"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.2)}

  {floor_band(354, 98, "屋外\n広場")}
  {box(144, 366, 376, 74, "乗り物広場（有料）", ["変わり種自転車・ミニ機関車", "12〜2月は平日休止（冬休み開館日は営業）"], GREEN, GREEN_EDGE, "#2d5721", 12.8, 10.4)}
  {box(536, 366, 380, 74, "5つの広場（屋外無料エリア）", ["のびのび遊べる芝生や自然の広場", "屋外多目的トイレ3か所整備"], GREEN, GREEN_EDGE, "#2d5721", 12.8, 10.4)}

  {note_strip(28, 464, 904, 28, "屋内外の展示・広場をあわせて1日楽しめます。個人利用の撮影は他来園者への配慮を前提に可（ドローン等持ち込み禁止）。")}
'''
    return svg_shell(
        "栃木県子ども総合科学館",
        "館内展示・屋外広場 構成図",
        body,
        [
            (BLUE, BLUE_EDGE, "宇宙・天文・科学展示"),
            (TEAL, TEAL_EDGE, "くらし・環境展示"),
            (ROSE, ROSE_EDGE, "キッズ・企画展"),
            (WARM, WARM_EDGE, "実演ショー"),
            (GREEN, GREEN_EDGE, "屋外広場・乗り物"),
        ],
        "栃木県子ども総合科学館 公式利用案内・施設構成",
    )


def build_tomioka_silk_mill() -> str:
    body = f'''
  {floor_band(84, 150, "中心\n国宝3棟")}
  {box(144, 96, 250, 126, "国宝 東置繭所", ["創業時に建てられた繭倉庫", "展示・情報案内の中核棟", "木骨煉瓦造の歴史的建築"], ROSE, ROSE_EDGE, "#6a2745", 13.4, 10.6, badge="国宝", badge_fill=ROSE_EDGE)}
  {box(408, 96, 250, 126, "国宝 繰糸所", ["繭から生糸を引いた巨大工場棟", "トラス構造の広い無柱空間", "鉄製繰糸器などの産業遺産"], BLUE, BLUE_EDGE, "#1e4b73", 13.4, 10.6, badge="国宝", badge_fill=BLUE_EDGE)}
  {box(672, 96, 244, 126, "国宝 西置繭所", ["東置繭所と対になる繭倉庫", "2020年保存整備工事完了", "1階耐震補強・多目的ホール"], ROSE, ROSE_EDGE, "#6a2745", 13.4, 10.6, badge="国宝", badge_fill=ROSE_EDGE)}

  <line x1="394" y1="159" x2="408" y2="159" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="658" y1="159" x2="672" y2="159" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {floor_band(248, 104, "受付・\n見学動線")}
  {box(144, 260, 290, 80, "旧韮塚製糸場（券売機・入口）", ["個人見学料の支払窓口", "現金・各種電子決済に対応"], WARM, WARM_EDGE, "#704d1f", 12.8, 10.4)}
  {box(448, 260, 240, 80, "解説ガイドツアー起点", ["解説員による約40分の案内", "参加費：大人200円・小中100円"], TEAL, TEAL_EDGE, "#1f5951", 12.8, 10.4)}
  {box(702, 260, 214, 80, "富岡シルク体験・販売", ["絹産業遺産群の情報発信", "みやげ・関連資料コーナー"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.3)}

  {floor_band(364, 90, "敷地全体\n回遊")}
  {box(144, 376, 772, 66, "世界遺産「富岡製糸場と絹産業遺産群」史跡エリア", ["明治5年創業のレンガ造り・木骨煉瓦造建造物群を徒歩で回遊しながら近代化の歴史を学ぶ", "上信電鉄 上州富岡駅から徒歩約15分（年末12月29〜31日休場）"], GREEN, GREEN_EDGE, "#2d5721", 13.0, 10.5)}

  {note_strip(28, 464, 904, 28, "混雑時は各建造物内で入場制限を行う場合があります。東・西置繭所と繰糸所はいずれも2014年国宝指定の建造物です。")}
'''
    return svg_shell(
        "富岡製糸場",
        "主要建造物・見学構成図",
        body,
        [
            (ROSE, ROSE_EDGE, "国宝（置繭所）"),
            (BLUE, BLUE_EDGE, "国宝（繰糸所）"),
            (WARM, WARM_EDGE, "受付・券売"),
            (TEAL, TEAL_EDGE, "解説ガイド"),
            (GREEN, GREEN_EDGE, "史跡回遊エリア"),
        ],
        "富岡市観光公式（しるくるとみおか）富岡製糸場案内",
    )


def build_gunma_museum_of_natural_history() -> str:
    body = f'''
  {floor_band(84, 168, "前半\n宇宙〜自然")}
  {box(144, 96, 248, 144, "1・導入ゾーン", ["現代人から進化をさかのぼり", "宇宙誕生まで一気にたどる", "「138億年はるかなる旅」の起点"], SLATE, SLATE_EDGE, "#344459", 13.0, 10.4, badge="01", badge_fill=SLATE_EDGE)}
  {box(406, 96, 248, 144, "2・地球の時代", ["地球の成り立ちと生命の進化", "恐竜骨格など貴重な標本展示", "絶滅や進化の謎をひもとく"], BLUE, BLUE_EDGE, "#1e4b73", 13.0, 10.4, badge="02", badge_fill=BLUE_EDGE)}
  {box(668, 96, 248, 144, "3・群馬の自然と環境", ["低地から高地まで多様な自然", "群馬県の動植物をリアルに再現", "尾瀬シアター映像を上映"], GREEN, GREEN_EDGE, "#2d5721", 13.0, 10.4, badge="03", badge_fill=GREEN_EDGE)}

  <line x1="392" y1="168" x2="406" y2="168" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="654" y1="168" x2="668" y2="168" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {floor_band(264, 184, "後半\n進化〜未来")}
  {box(144, 276, 248, 114, "4・ダーウィンの部屋", ["世界中から集めた多様な標本", "触れて調べられる体験展示", "進化について楽しく学ぶ空間"], WARM, WARM_EDGE, "#704d1f", 13.0, 10.4, badge="04", badge_fill=WARM_EDGE)}
  {box(406, 276, 248, 114, "5・自然界におけるヒト", ["ヒトも地球に暮らす生き物の一員", "人類が進化してきた過程を", "比較展示とともに紹介"], ROSE, ROSE_EDGE, "#6a2745", 13.0, 10.4, badge="05", badge_fill=ROSE_EDGE)}
  {box(668, 276, 248, 114, "6・かけがえのない地球", ["人間活動と地球環境のつながり", "未来へ自然を守るために", "私たちができることを考える"], TEAL, TEAL_EDGE, "#1f5951", 13.0, 10.4, badge="06", badge_fill=TEAL_EDGE)}

  <line x1="392" y1="333" x2="406" y2="333" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="654" y1="333" x2="668" y2="333" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {box(144, 400, 772, 36, "中庭・自販機コーナー・休憩スペース（展示室内は飲食禁止）", [], "#f8f6f0", PAPER_EDGE, SUB, 11.8, 10.0, rx=6, sw=1.1)}

  {note_strip(28, 464, 904, 28, "館内はエレベーター完備・車いすやベビーカー貸出あり。常設展は6つのテーマを順路に沿って巡る構成です。")}
'''
    return svg_shell(
        "群馬県立自然史博物館",
        "常設展示6テーマ 構成図",
        body,
        [
            (BLUE, BLUE_EDGE, "地球史・恐竜"),
            (GREEN, GREEN_EDGE, "群馬の自然・尾瀬"),
            (WARM, WARM_EDGE, "体験標本室"),
            (ROSE, ROSE_EDGE, "人類進化"),
            (TEAL, TEAL_EDGE, "環境保全"),
        ],
        "群馬県立自然史博物館 公式常設展案内",
    )


DIAGRAMS = {
    "ibaraki": [
        {
            "id": "ibaraki-nature-museum",
            "name": "ミュージアムパーク茨城県自然博物館",
            "filename": "overview.svg",
            "title": "本館・野外施設 構成図",
            "caption": "公式の館内・野外施設案内をもとに、屋上展望・第1〜5展示室・図書室・15.8ha野外フィールドの対応を整理した概念図。",
            "alt": "ミュージアムパーク茨城県自然博物館の本館展示室と野外施設の構成図",
            "source_url": "https://www.nat.museum.ibk.ed.jp/information/facility",
            "source_label": "ミュージアムパーク茨城県自然博物館 公式館内・野外施設案内",
            "keywords": ["自然史", "恐竜", "屋外施設", "構成図", "フロア"],
            "floor_guide": {
                "official_map_url": "https://www.nat.museum.ibk.ed.jp/information/facility",
                "summary": "本館3階建ての展示室・図書室・映像ホール・屋上展望と、15.8haの野外フィールドを組み合わせた構成。",
                "zones": [
                    {"area": "屋上・3階", "name": "屋上展望・映像ホール", "detail": "菅生沼・筑波山・富士山を望む展望エリアと、自然映画を上映する映像ホール"},
                    {"area": "本館展示室", "name": "第1〜5展示室・企画展示室", "detail": "進化する宇宙・地球の生い立ち・自然のしくみ・生命のしくみ・茨城の自然情報"},
                    {"area": "1階", "name": "図書室・実験観察室・飲食", "detail": "自然科学図書、映像ブース、レストラン、売店、指導者相談室"},
                    {"area": "野外施設", "name": "15.8haフィールド・セミナーハウス", "detail": "雑木林・水辺観察エリアと休憩・研修用の多目的施設"},
                ],
                "source_urls": ["https://www.nat.museum.ibk.ed.jp/information/facility", "https://www.nat.museum.ibk.ed.jp/information/outdoor"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_ibaraki_nature_museum,
        },
        {
            "id": "aquaworld-oarai",
            "name": "アクアワールド茨城県大洗水族館",
            "filename": "overview.svg",
            "title": "2〜7階 館内フロア構成図",
            "caption": "公式の館内マップをもとに、出会いの海の大水槽・サメの海・オーシャンシアター・展望フロアの階層構成を整理した概念図。",
            "alt": "アクアワールド茨城県大洗水族館の2階から7階の館内フロア構成図",
            "source_url": "https://www.aquaworld-oarai.com/floor/",
            "source_label": "アクアワールド茨城県大洗水族館 公式館内マップ",
            "keywords": ["水族館", "サメ", "大水槽", "フロア", "構成図"],
            "floor_guide": {
                "official_map_url": "https://www.aquaworld-oarai.com/floor/",
                "summary": "2階〜7階の多層構成で、大水槽・サメ展示・イルカ＆アシカショー・屋外テラス・展望エリアを巡れる。",
                "zones": [
                    {"area": "2階", "name": "出会いの海の大水槽・くらげ365", "detail": "オーシャンホール・大水槽・クラゲ展示・ペンギン水中観覧"},
                    {"area": "3階", "name": "出入口・大洗の生物・サメの海", "detail": "シャークダディズルーム・カフェ・屋外オーシャンテラス"},
                    {"area": "4〜5階", "name": "オーシャンシアター・水辺展示", "detail": "タッチングプール・つながる水辺・メダカの学校・企画展示室"},
                    {"area": "6〜7階", "name": "なごみの海・展望フロア", "detail": "海側・陸側の展望エリア"},
                ],
                "source_urls": ["https://www.aquaworld-oarai.com/floor/"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_aquaworld_oarai,
        },
    ],
    "tochigi": [
        {
            "id": "tochigi-prefectural-museum",
            "name": "栃木県立博物館",
            "filename": "overview.svg",
            "title": "館内展示・スロープ構成図",
            "caption": "公式の施設紹介をもとに、1階入口・講堂、スロープ展示（垂直分布）、2階の歴史・自然系展示室の配置関係を整理した概念図。",
            "alt": "栃木県立博物館の1階・スロープ展示・2階展示室の構成図",
            "source_url": "https://www.muse.pref.tochigi.lg.jp/info/list.html",
            "source_label": "栃木県立博物館 公式施設紹介",
            "keywords": ["博物館", "スロープ展示", "歴史", "自然", "構成図"],
            "floor_guide": {
                "official_map_url": "https://www.muse.pref.tochigi.lg.jp/info/list.html",
                "summary": "1階エントランスから垂直分布を体感するスロープ展示を上がり、2階の歴史・自然系展示室を巡る構成。",
                "zones": [
                    {"area": "1階", "name": "エントランス・講堂・研修室", "detail": "受付・ミュージアムショップ・学習空間"},
                    {"area": "スロープ", "name": "垂直分布スロープ展示", "detail": "落葉広葉樹林帯・常緑針葉樹林帯・高山帯の植生変化"},
                    {"area": "2階", "name": "展示室1（歴史・考古）", "detail": "地質時代の栃木から古墳・中世・江戸・近代・現代まで"},
                    {"area": "2階", "name": "展示室2（自然）・企画展示室", "detail": "雑木林・水辺・岩石鉱物化石・企画展・レストラン"},
                ],
                "source_urls": ["https://www.muse.pref.tochigi.lg.jp/info/list.html", "https://www.muse.pref.tochigi.lg.jp/other/faq.html"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_tochigi_prefectural_museum,
        },
        {
            "id": "tochigi-science-museum",
            "name": "栃木県子ども総合科学館",
            "filename": "overview.svg",
            "title": "館内展示・屋外広場 構成図",
            "caption": "公式の利用案内をもとに、プラネタリウム・天文台・本館展示ゾーン・屋外の乗り物広場と5つの広場の構成を整理した概念図。",
            "alt": "栃木県子ども総合科学館の館内展示ゾーンと屋外広場の構成図",
            "source_url": "https://www.t-csm.jp/guide",
            "source_label": "栃木県子ども総合科学館 公式利用案内・施設構成",
            "keywords": ["科学館", "プラネタリウム", "乗り物広場", "構成図"],
            "floor_guide": {
                "official_map_url": "https://www.t-csm.jp/guide",
                "summary": "本館の各科学展示ゾーンとプラネタリウム・天文台、屋外の乗り物広場・5つの広場で構成される体験型施設。",
                "zones": [
                    {"area": "本館展示", "name": "宇宙・地球・生命・くらし・環境", "detail": "ベーシックゾーン・キッズゾーン・サイエンスショー・企画展"},
                    {"area": "宇宙・観察", "name": "プラネタリウム・天文台", "detail": "別途観覧料のプラネタリウムと天体観望設備"},
                    {"area": "屋外広場", "name": "乗り物広場・5つの広場", "detail": "変わり種自転車・ミニ機関車（冬期平日休止）と芝生広場"},
                ],
                "source_urls": ["https://www.t-csm.jp/guide", "https://t-csm.jp/"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_tochigi_science_museum,
        },
    ],
    "gunma": [
        {
            "id": "tomioka-silk-mill",
            "name": "富岡製糸場",
            "filename": "overview.svg",
            "title": "主要建造物・見学構成図",
            "caption": "富岡市観光公式案内をもとに、国宝3棟（東置繭所・繰糸所・西置繭所）と券売窓口・解説ガイドツアー動線を整理した概念図。",
            "alt": "富岡製糸場の国宝3棟と見学動線の構成図",
            "source_url": "https://www.tomioka-silk.jp/_tomioka-silk-mill/guide/building.html",
            "source_label": "富岡市観光公式 富岡製糸場案内",
            "keywords": ["世界遺産", "国宝", "繰糸所", "置繭所", "配置図"],
            "floor_guide": {
                "official_map_url": "https://www.tomioka-silk.jp/_tomioka-silk-mill/guide/building.html",
                "summary": "国宝の繰糸所・東置繭所・西置繭所を中心に、旧韮塚製糸場の券売窓口から史跡全体を回遊する構成。",
                "zones": [
                    {"area": "国宝", "name": "東置繭所・西置繭所", "detail": "木骨煉瓦造の繭倉庫（西置繭所は2020年保存整備完了・多目的ホール）"},
                    {"area": "国宝", "name": "繰糸所", "detail": "明治期の大規模製糸工場棟と繰糸設備"},
                    {"area": "入口・動線", "name": "旧韮塚製糸場・ガイドツアー起点", "detail": "個人券売機および約40分の解説ガイド案内出発点"},
                ],
                "source_urls": ["https://www.tomioka-silk.jp/_tomioka-silk-mill/guide/building.html", "https://www.tomioka-silk.jp/_tomioka-silk-mill/about/place.html"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_tomioka_silk_mill,
        },
        {
            "id": "gunma-museum-of-natural-history",
            "name": "群馬県立自然史博物館",
            "filename": "overview.svg",
            "title": "常設展示6テーマ 構成図",
            "caption": "公式の常設展案内をもとに、導入から地球の時代・群馬の自然・ダーウィンの部屋・ヒト・地球環境までの6章構成を整理した概念図。",
            "alt": "群馬県立自然史博物館の常設展示6テーマの構成図",
            "source_url": "https://www.gmnh.pref.gunma.jp/exhibition/permanent/",
            "source_label": "群馬県立自然史博物館 公式常設展案内",
            "keywords": ["自然史", "恐竜", "尾瀬", "展示順路", "構成図"],
            "floor_guide": {
                "official_map_url": "https://www.gmnh.pref.gunma.jp/exhibition/permanent/",
                "summary": "「138億年はるかなる旅」をテーマに6つの常設ゾーンを順路に沿って学ぶ構成。",
                "zones": [
                    {"area": "前半", "name": "導入・地球の時代・群馬の自然と環境", "detail": "宇宙誕生から恐竜・進化・群馬の多様な自然と尾瀬シアター"},
                    {"area": "後半", "name": "ダーウィンの部屋・ヒト・地球環境", "detail": "体験型標本室、人類進化の過程、環境保全の課題"},
                    {"area": "共用", "name": "中庭・自販機コーナー", "detail": "展示室内飲食禁止のため休憩・飲食スペースとして利用可能"},
                ],
                "source_urls": ["https://www.gmnh.pref.gunma.jp/exhibition/permanent/", "https://www.gmnh.pref.gunma.jp/guide/aboutmuseum/"],
                "verified_at": VERIFIED_AT,
            },
            "builder": build_gunma_museum_of_natural_history,
        },
    ],
}


def validate_svg(svg_text: str, label: str) -> None:
    root = ET.fromstring(svg_text)
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            txt = "".join(elem.itertext())
            if re.search(r"[A-Za-z]", txt):
                raise ValueError(f"ASCII letter found in {label} <{tag}>: {txt!r}")
    if "**" in svg_text:
        raise ValueError(f"Markdown bold found in {label}")
    if "いわたい" in svg_text:
        raise ValueError(f"Wrong author reading found in {label}")


def main() -> None:
    total = 0
    for area, items in DIAGRAMS.items():
        facilities: dict[str, dict] = {}
        for item in items:
            fid = item["id"]
            rel_path = f"assets/diagrams/{area}/{fid}/{item['filename']}"
            out_file = BASE_DIR / rel_path
            out_file.parent.mkdir(parents=True, exist_ok=True)
            svg_text = item["builder"]()
            validate_svg(svg_text, f"{area}/{fid}")
            out_file.write_text(svg_text, encoding="utf-8")
            facilities[fid] = {
                "name": item["name"],
                "diagrams": [
                    {
                        "id": f"{fid}-overview",
                        "title": item["title"],
                        "src": rel_path,
                        "alt": item["alt"],
                        "caption": item["caption"],
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとにした概念図）",
                        "official_map_url": item["floor_guide"]["official_map_url"],
                        "source_url": item["source_url"],
                        "source_label": item["source_label"],
                        "verified_at": VERIFIED_AT,
                        "keywords": item["keywords"],
                        "aspect": "図版・配置図",
                    }
                ],
                "floor_guide": item["floor_guide"],
                "search_keywords": item["keywords"],
            }
            total += 1
            print(f"WROTE {rel_path} ({len(svg_text.encode('utf-8'))} bytes)")

        reg_path = BASE_DIR / "data" / "areas" / area / "diagrams_registry.json"
        reg_path.parent.mkdir(parents=True, exist_ok=True)
        reg_path.write_text(json.dumps(facilities, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"WROTE {reg_path.relative_to(BASE_DIR)} ({len(facilities)} facilities)")

    print(f"DONE: Generated and validated {total} pure-Japanese SVGs across 3 prefectures.")


if __name__ == "__main__":
    main()
