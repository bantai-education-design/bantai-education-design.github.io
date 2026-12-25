#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
首都圏3県（埼玉県・神奈川県・千葉県）の主要6施設の純日本語SVG構成図・配置図と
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

FOOTER_DISCLAIMER = "※公式案内に基づく概念構成図です。最新・詳細な館内配置は公式フロアマップをご確認ください。"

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
  <text class="t-ui" x="28" y="548" font-size="11.2" fill="#4f483b">{esc(FOOTER_DISCLAIMER)}</text>
  <text class="t-ui" x="932" y="548" text-anchor="end" font-size="11" fill="#5e5648">出典：{esc(source_label)}（確認：{VERIFIED_AT.replace("-", "年", 1).replace("-", "月", 1)}日）</text>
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
        bw = max(30, len(badge) * 11.5 + 14)
        parts.append(f'<rect x="{x + 8}" y="{y + 7}" width="{bw}" height="20" rx="10" fill="{badge_fill}"/>')
        parts.append(
            f'<text class="t-ui" x="{x + 8 + bw / 2:.1f}" y="{y + 21}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">{esc(badge)}</text>'
        )
        ty = max(ty, y + 42)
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
    return f'''<rect x="28" y="{y}" width="904" height="{h}" rx="10" fill="{fill}" stroke="{PAPER_EDGE}" stroke-width="1.2"/>
  <rect x="38" y="{y + 10}" width="92" height="{h - 20}" rx="8" fill="{NAVY}"/>
  <text class="t-ui" x="84" y="{y + h / 2 + 5:.1f}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#f3e09f">{esc(label)}</text>'''


def note_strip(x: float, y: float, w: float, h: float, text: str) -> str:
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.2"/>
  <text class="t-ui" x="{x + 12}" y="{y + h / 2 + 4.2:.1f}" font-size="11.2" fill="#5e430b">{esc(text)}</text>'''


def build_railway_museum_saitama() -> str:
    body = f'''
  {floor_band(84, 76, "4階・屋上")}
  {box(144, 96, 250, 52, "パノラマデッキ", ["走行する新幹線や在来線を眺望"], GREEN, GREEN_EDGE, "#2d5721", 13, 10.6)}
  {box(410, 96, 250, 52, "トレインテラス", ["南館4階の屋外展望エリア"], GREEN, GREEN_EDGE, "#2d5721", 13, 10.6)}
  {box(676, 96, 240, 52, "ビューレストラン", ["食事しながら列車を一望"], WARM, WARM_EDGE, "#704d1f", 13, 10.6)}

  {floor_band(170, 78, "3階")}
  {box(144, 182, 250, 54, "科学ステーション（3階）", ["鉄道を支える技術と原理を紹介"], BLUE, BLUE_EDGE, "#1e4b73", 13, 10.6)}
  {box(410, 182, 250, 54, "新幹線ラウンジ", ["新幹線と新交通の走行を間近に鑑賞"], WARM, WARM_EDGE, "#704d1f", 13, 10.6)}
  {box(676, 182, 240, 54, "歴史ステーション", ["日本の鉄道の歩みを年代順に展示"], ROSE, ROSE_EDGE, "#6a2745", 13, 10.6)}

  {floor_band(258, 92, "2階")}
  {box(144, 270, 246, 68, "科学・未来ステーション", ["鉄道の科学や未来の姿を体験", "てっぱくシアター・企画展示室"], BLUE, BLUE_EDGE, "#1e4b73", 12.6, 10.4)}
  {box(402, 270, 252, 68, "鉄道ジオラマ・飲食・資料", ["大型鉄道模型・ライブラリー", "トレインレストラン日本食堂"], WARM, WARM_EDGE, "#704d1f", 12.6, 10.4)}
  {box(666, 270, 250, 68, "車両展示2階・仕事・体験", ["鉄道車両年表・鉄道文化ギャラリー", "運転士体験教室・模擬運転室"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.4)}

  {floor_band(360, 96, "1階")}
  {box(144, 372, 266, 72, "車両ステーション（1階）", ["36両の実物車両が並ぶ中心展示", "蒸気機関車運転体験・駅弁屋"], ROSE, ROSE_EDGE, "#6a2745", 12.8, 10.4)}
  {box(422, 372, 242, 72, "仕事ステーション・入館窓口", ["車掌体験・エントランス案内", "南館・本館をつなぐ連絡動線"], BLUE, BLUE_EDGE, "#1e4b73", 12.8, 10.4)}
  {box(676, 372, 240, 72, "ミニ運転列車・売店・広場", ["てっぱくひろば・キッズプラザ", "ミュージアムショップ（トレニアート）"], TEAL, TEAL_EDGE, "#1f5951", 12.6, 10.3)}

  {note_strip(28, 464, 904, 28, "館内床面にエントランスを起点とした距離標を配置。本館と南館を行き来しながら5つのステーションを見学できます。")}
'''
    legend = [
        (ROSE, ROSE_EDGE, "車両・歴史展示"),
        (BLUE, BLUE_EDGE, "科学・仕事・未来"),
        (TEAL, TEAL_EDGE, "屋外体験・売店"),
        (WARM, WARM_EDGE, "展望・飲食・資料"),
        (GREEN, GREEN_EDGE, "屋上展望デッキ"),
    ]
    return svg_shell("鉄道博物館", "1階〜4階・屋上 断面構成図", body, legend, "鉄道博物館 公式フロアマップ")


def build_saitama_rekimin() -> str:
    row1 = [
        ("第1室", "旧石器〜弥生", "狩りから稲作へ", "考古特集展示も併設"),
        ("第2室", "古墳時代", "鉄剣は語る", "稲荷山古墳の出土品"),
        ("第3室", "奈良〜南北朝", "武蔵武士", "武士の成立と信仰"),
        ("第4室", "美術展示室", "小さな美術館", "季節ごとの工芸・絵画"),
        ("第5室", "室町〜戦国", "乱世に生きる", "北武蔵の戦乱と文化"),
    ]
    row2 = [
        ("第6室", "板碑", "武士の心", "中世の石造供養塔婆"),
        ("第7室", "江戸時代（前半）", "幕府の支配と村", "川越・忍藩などの資料"),
        ("第8室", "江戸時代（後半）", "成長とゆらぎ", "新田開発と地場産業"),
        ("第9室", "明治〜現代", "激動の時代", "近代化・復興と産業"),
        ("第10室", "民俗展示室", "火とくらし", "暮らし・祭りと技"),
    ]
    parts = [
        f'<rect x="28" y="84" width="904" height="404" rx="12" fill="#f3f1ea" stroke="{PAPER_EDGE}" stroke-width="1.2"/>',
        f'<text class="t-ui" x="48" y="112" font-size="13.5" font-weight="700" fill="{NAVY}">常設展示室「埼玉における人々のくらしと文化」（時代順の見学構成）</text>',
    ]
    bx_w = 160
    gap = 18
    start_x = 48
    for i, (badge, title, sub1, sub2) in enumerate(row1):
        x = start_x + i * (bx_w + gap)
        fill, stroke, tcol = (ROSE, ROSE_EDGE, "#6a2745") if i == 3 else (WARM, WARM_EDGE, "#6c481c")
        parts.append(box(x, 128, bx_w, 120, title, [sub1, sub2], fill, stroke, tcol, 13, 10.6, badge=badge, badge_fill=NAVY_SOFT))
        if i < 4:
            parts.append(
                f'<line x1="{x + bx_w + 2}" y1="188" x2="{x + bx_w + gap - 3}" y2="188" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>'
            )

    # 折り返し矢印（第5室→第6室）
    parts.append(
        f'<path d="M 840 250 L 840 264 L 128 264 L 128 275" fill="none" stroke="{NAVY_SOFT}" stroke-width="2" stroke-dasharray="5,4" marker-end="url(#arrow)"/>'
    )

    for i, (badge, title, sub1, sub2) in enumerate(row2):
        x = start_x + i * (bx_w + gap)
        fill, stroke, tcol = (TEAL, TEAL_EDGE, "#1f5951") if i == 4 else (BLUE, BLUE_EDGE, "#1e4b73")
        parts.append(box(x, 280, bx_w, 120, title, [sub1, sub2], fill, stroke, tcol, 12.6, 10.5, badge=badge, badge_fill=NAVY))
        if i < 4:
            parts.append(
                f'<line x1="{x + bx_w + 2}" y1="340" x2="{x + bx_w + gap - 3}" y2="340" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>'
            )

    parts.append(box(48, 416, 420, 42, "特別展示室・企画展エリア", ["期間限定の特別展を開催（別料金の場合あり）"], SLATE, SLATE_EDGE, "#344459", 12, 10.2))
    parts.append(box(492, 416, 420, 42, "講堂・講座室・ゆめ・体験ひろば", ["学習プログラム・売店・授乳室（赤ちゃんの駅）"], GREEN, GREEN_EDGE, "#2d5721", 12, 10.2))
    parts.append(note_strip(48, 464, 864, 20, "建築家・前川國男氏設計（1971年竣工）。各展示室で期間限定の特集展示・コラム展示も実施されています。"))

    legend = [
        (WARM, WARM_EDGE, "古代〜戦国"),
        (ROSE, ROSE_EDGE, "美術展示室"),
        (BLUE, BLUE_EDGE, "中世石塔・近世・近現代"),
        (TEAL, TEAL_EDGE, "民俗展示室"),
        (GREEN, GREEN_EDGE, "体験・学習施設"),
    ]
    return svg_shell("埼玉県立歴史と民俗の博物館", "第1室〜第10室 展示構成図", "\n  ".join(parts), legend, "埼玉県立歴史と民俗の博物館 公式常設展案内")


def build_cupnoodles_museum_yokohama() -> str:
    body = f'''
  {floor_band(86, 86, "4階")}
  {box(144, 100, 376, 58, "カップヌードルパーク", ["自分が麺となり製麺から出荷までを", "体感する子ども向けアスレチック"], TEAL, TEAL_EDGE, "#1f5951", 13.5, 10.6)}
  {box(536, 100, 380, 58, "ワールド麺ロード", ["安藤百福が歩んだ麺のルーツ8種の", "屋台型フードアトラクション"], WARM, WARM_EDGE, "#704d1f", 13.5, 10.6)}

  {floor_band(182, 86, "3階")}
  {box(144, 196, 376, 58, "マイカップヌードルファクトリー", ["自分でデザインした容器に好みの", "スープと具材を選ぶ体験工房"], ROSE, ROSE_EDGE, "#6a2745", 13.5, 10.6)}
  {box(536, 196, 380, 58, "チキンラーメンファクトリー", ["小麦粉からこねて瞬間油熱乾燥法まで", "手作りする体験工房（事前予約制）"], ROSE, ROSE_EDGE, "#6a2745", 13.5, 10.6)}

  {floor_band(278, 92, "2階")}
  {box(144, 290, 246, 68, "ヒストリーキューブ", ["世界へ広がった即席麺の", "パッケージが並ぶ展示空間"], BLUE, BLUE_EDGE, "#1e4b73", 12.6, 10.4)}
  {box(402, 290, 250, 68, "百福シアター・研究小屋", ["開発の歩みを映像でたどり", "発明当時の小屋を忠実に再現"], BLUE, BLUE_EDGE, "#1e4b73", 12.6, 10.4)}
  {box(664, 290, 252, 68, "創造的思考ボックス・年表", ["安藤百福ヒストリー（約58メートル）", "と6つの発想のヒント"], BLUE, BLUE_EDGE, "#1e4b73", 12.4, 10.4)}

  {floor_band(380, 76, "1階")}
  {box(144, 392, 412, 52, "エントランスホール・総合受付", ["入館券販売・案内・団体受付"], SLATE, SLATE_EDGE, "#344459", 13.2, 10.6)}
  {box(572, 392, 344, 52, "ミュージアムショップ", ["限定グッズ・お土産（入店無料）"], WARM, WARM_EDGE, "#704d1f", 13.2, 10.6)}

  {note_strip(28, 464, 904, 28, "入館料（高校生以下無料）とは別に、3階・4階の各体験工房・飲食は別料金や事前予約・整理券が必要です。")}
'''
    legend = [
        (SLATE, SLATE_EDGE, "受付・案内"),
        (BLUE, BLUE_EDGE, "常設展示・映像"),
        (ROSE, ROSE_EDGE, "手作り体験工房"),
        (TEAL, TEAL_EDGE, "体感遊び場"),
        (WARM, WARM_EDGE, "飲食・売店"),
    ]
    return svg_shell("カップヌードルミュージアム 横浜", "1階〜4階 断面構成図", body, legend, "公式展示・利用案内および横浜市観光案内")


def build_sankeien_garden() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#f3f1ea" stroke="{PAPER_EDGE}" stroke-width="1.2"/>

  <!-- 外苑エリア -->
  <rect x="48" y="102" width="420" height="278" rx="10" fill="#eef6ea" stroke="{GREEN_EDGE}" stroke-width="1.5"/>
  <rect x="64" y="114" width="210" height="24" rx="12" fill="#3a6b2e"/>
  <text class="t-ui" x="169" y="130" text-anchor="middle" font-size="11.5" font-weight="700" fill="#ffffff">外苑（明治39年公開・四季の花）</text>

  {box(68, 150, 184, 62, "旧燈明寺三重塔", ["重要文化財・室町時代", "園内を象徴する高台の塔"], WARM, WARM_EDGE, "#6c481c", 12.6, 10.4)}
  {box(264, 150, 184, 62, "旧燈明寺本堂", ["重要文化財", "旧東慶寺仏殿も隣接"], WARM, WARM_EDGE, "#6c481c", 12.6, 10.4)}
  {box(68, 224, 184, 62, "旧矢箆原家住宅", ["重要文化財・合掌造り", "飛騨地方から移築"], WARM, WARM_EDGE, "#6c481c", 12.6, 10.4)}
  {box(264, 224, 184, 62, "鶴翔閣・茶庵群", ["鶴翔閣（市指定文化財）", "林洞庵・横笛庵"], SLATE, SLATE_EDGE, "#344459", 12.4, 10.3)}
  {box(68, 298, 380, 62, "大池と四季の花々（外苑散策路）", ["ウメ・サクラ・ハナショウブ・ハスなどを鑑賞", "池沿いの平坦な遊歩道から眺望"], WATER, WATER_EDGE, "#21577e", 12.4, 10.3)}

  <!-- 内苑エリア -->
  <rect x="492" y="102" width="420" height="278" rx="10" fill="#f7f1e6" stroke="{WARM_EDGE}" stroke-width="1.5"/>
  <rect x="508" y="114" width="218" height="24" rx="12" fill="#8f6327"/>
  <text class="t-ui" x="617" y="130" text-anchor="middle" font-size="11.5" font-weight="700" fill="#ffffff">内苑（旧原家私邸・古建築の庭）</text>

  {box(512, 150, 380, 64, "臨春閣（重要文化財）", ["江戸時代初期・紀州徳川家の別荘建築", "雁行形に3棟が連なる内苑の中心景観"], ROSE, ROSE_EDGE, "#6a2745", 13, 10.5)}
  {box(512, 226, 184, 62, "聴秋閣・春草廬", ["ともに重要文化財", "紅葉期に人気の小径"], WARM, WARM_EDGE, "#6c481c", 12.6, 10.4)}
  {box(708, 226, 184, 62, "月華殿・天授院", ["旧天瑞寺寿塔覆堂ほか", "歴史ある仏堂・茶室"], WARM, WARM_EDGE, "#6c481c", 12.6, 10.4)}
  {box(512, 300, 380, 60, "御門・白雲邸・金毛窟・蓮華院", ["御門・白雲邸は横浜市指定有形文化財", "静かな樹林と池泉の景観"], GREEN, GREEN_EDGE, "#2d5721", 12.4, 10.3)}

  <!-- 連絡矢印 -->
  <line x1="468" y1="242" x2="492" y2="242" stroke="{NAVY_SOFT}" stroke-width="2.2" marker-end="url(#arrow)" marker-start="url(#arrow)"/>

  <!-- 入口・記念館 -->
  {box(120, 396, 320, 56, "正門（入口・券売）", ["根岸駅方面から市営バス利用"], SLATE, SLATE_EDGE, "#344459", 13, 10.5)}
  {box(520, 396, 320, 56, "三溪記念館", ["原三溪や三溪園の資料・美術品を展示"], BLUE, BLUE_EDGE, "#1e4b73", 13, 10.5)}
  <line x1="280" y1="396" x2="280" y2="380" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="680" y1="396" x2="680" y2="380" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {note_strip(48, 462, 864, 24, "国の重要文化財10棟・横浜市指定有形文化財3棟を含む17棟の古建築が配置された日本庭園の概念図です。")}
'''
    legend = [
        (WARM, WARM_EDGE, "重要文化財等の古建築"),
        (ROSE, ROSE_EDGE, "内苑の中心建築"),
        (WATER, WATER_EDGE, "池・花の名所"),
        (BLUE, BLUE_EDGE, "記念館・展示"),
        (GREEN, GREEN_EDGE, "庭園・樹林"),
    ]
    return svg_shell("三溪園", "外苑・内苑 エリア概念図", body, legend, "三溪園 公式古建築・庭園案内")


def build_rekihaku_national_museum() -> str:
    body = f'''
  {floor_band(84, 176, "1階")}
  {box(144, 96, 168, 84, "総合案内・券売", ["車いす・ベビーカー貸出", "救護室・コインロッカー"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.2)}
  {box(324, 96, 184, 84, "第1展示室", ["先史・古代", "約3万7千年前〜10世紀"], WARM, WARM_EDGE, "#6c481c", 13.5, 10.5, badge="1", badge_fill=NAVY)}
  {box(520, 96, 184, 84, "第2展示室", ["中世", "2027年1〜2月一時閉室"], WARM, WARM_EDGE, "#6c481c", 13.5, 10.2, badge="2", badge_fill=NAVY)}
  {box(716, 96, 198, 84, "第3展示室", ["近世", "江戸の暮らしと社会"], WARM, WARM_EDGE, "#6c481c", 13.5, 10.5, badge="3", badge_fill=NAVY)}

  <line x1="508" y1="138" x2="518" y2="138" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="704" y1="138" x2="714" y2="138" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {box(144, 192, 250, 56, "ガイダンスルーム・講堂", ["団体向け説明・260名収容"], GREEN, GREEN_EDGE, "#2d5721", 12.4, 10.2)}
  {box(408, 192, 250, 56, "レストラン", ["館内でのお食事・休憩"], TEAL, TEAL_EDGE, "#1f5951", 12.4, 10.2)}
  {box(672, 192, 242, 56, "ミュージアムショップ", ["図録・歴史関連書籍・土産"], TEAL, TEAL_EDGE, "#1f5951", 12.4, 10.2)}

  {floor_band(272, 182, "地下1階")}
  {box(144, 286, 200, 84, "第4展示室", ["民俗", "祈り・暮らし・伝承"], BLUE, BLUE_EDGE, "#1e4b73", 13.5, 10.5, badge="4", badge_fill=NAVY_SOFT)}
  {box(356, 286, 180, 84, "第5展示室", ["近代", "近代化するくらしと仕事"], BLUE, BLUE_EDGE, "#1e4b73", 13.5, 10.2, badge="5", badge_fill=NAVY_SOFT)}
  {box(548, 286, 180, 84, "第6展示室", ["現代", "戦後・高度成長と現在"], BLUE, BLUE_EDGE, "#1e4b73", 13.5, 10.2, badge="6", badge_fill=NAVY_SOFT)}
  {box(740, 286, 174, 84, "企画展示室", ["特別展・企画展会場", "（室内は撮影禁止）"], ROSE, ROSE_EDGE, "#6a2745", 13, 10.2)}

  <line x1="344" y1="328" x2="354" y2="328" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="536" y1="328" x2="546" y2="328" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {box(144, 382, 250, 58, "図書室・資料室", ["歴史・民俗の専門図書閲覧"], SLATE, SLATE_EDGE, "#344459", 12.4, 10.2)}
  {box(408, 382, 250, 58, "たいけんれきはく", ["学習キットを使った体験活動"], GREEN, GREEN_EDGE, "#2d5721", 12.4, 10.2)}
  {box(672, 382, 242, 58, "碑の小径（中庭回廊）", ["古代日本の碑10点の複製品"], GREEN, GREEN_EDGE, "#2d5721", 12.4, 10.2)}

  {note_strip(28, 464, 904, 28, "別棟・屋外に「くらしの植物苑」を併設（博物館半券で当日入苑可）。館内の筆記用具は鉛筆のみ使用できます。")}
'''
    legend = [
        (WARM, WARM_EDGE, "先史〜近世（1階）"),
        (BLUE, BLUE_EDGE, "民俗〜現代（地下1階）"),
        (ROSE, ROSE_EDGE, "企画展示室"),
        (GREEN, GREEN_EDGE, "体験・学習・中庭"),
        (TEAL, TEAL_EDGE, "レストラン・売店"),
    ]
    return svg_shell("国立歴史民俗博物館", "1階・地下1階 総合展示構成図", body, legend, "国立歴史民俗博物館 公式フロアマップ")


def build_boso_no_mura() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#f3f1ea" stroke="{PAPER_EDGE}" stroke-width="1.2"/>

  <!-- ふるさとの技体験エリア -->
  <rect x="48" y="102" width="420" height="346" rx="10" fill="#fbf3e6" stroke="{WARM_EDGE}" stroke-width="1.5"/>
  <rect x="64" y="114" width="246" height="24" rx="12" fill="#8f6327"/>
  <text class="t-ui" x="187" y="130" text-anchor="middle" font-size="11.5" font-weight="700" fill="#ffffff">ふるさとの技体験エリア（有料）</text>

  {box(68, 152, 184, 70, "商家の町並み", ["江戸後期〜明治の町並み", "火の見やぐら・稲荷等"], WARM, WARM_EDGE, "#6c481c", 13, 10.4)}
  {box(264, 152, 184, 70, "武家屋敷", ["佐倉の中級武士・武居家を", "モデルに再現した屋敷"], WARM, WARM_EDGE, "#6c481c", 13, 10.4)}
  {box(68, 236, 184, 70, "農家", ["上総・下総・安房地方の", "農家の暮らしと実演"], WARM, WARM_EDGE, "#6c481c", 13, 10.4)}
  {box(264, 236, 184, 70, "水車小屋・歌舞伎舞台", ["谷間の水車小屋と", "江戸末期の農村歌舞伎舞台"], ROSE, ROSE_EDGE, "#6a2745", 12.6, 10.3)}
  {box(68, 320, 380, 62, "総合案内「総屋」・お食事処「いんば」", ["そば・うどん・休憩・ミュージアムショップ"], TEAL, TEAL_EDGE, "#1f5951", 12.6, 10.4)}
  {box(68, 392, 380, 42, "体験演目・実演の拠点", ["季節・曜日ごとの伝統技術体験を実施"], GOLD_LIGHT, GOLD, "#5e430b", 12, 10.1)}

  <!-- 風土記の丘エリア -->
  <rect x="492" y="102" width="420" height="346" rx="10" fill="#edf5ea" stroke="{GREEN_EDGE}" stroke-width="1.5"/>
  <rect x="508" y="114" width="268" height="24" rx="12" fill="#3a6b2e"/>
  <text class="t-ui" x="642" y="130" text-anchor="middle" font-size="11.5" font-weight="700" fill="#ffffff">風土記の丘エリア（一部除き無料）</text>

  {box(512, 152, 380, 70, "風土記の丘資料館（有料）", ["千葉県内各地の遺跡から出土した", "考古資料を収蔵・展示"], BLUE, BLUE_EDGE, "#1e4b73", 13, 10.4)}
  {box(512, 236, 380, 70, "文化財建造物（重要文化財）", ["旧学習院初等科正堂（学校建築）", "旧御子神家住宅（安房郡の古民家）"], WARM, WARM_EDGE, "#6c481c", 12.8, 10.3)}
  {box(512, 320, 184, 62, "龍角寺古墳群", ["115基で構成される", "歴史ある古墳群を散策"], GREEN, GREEN_EDGE, "#2d5721", 12.6, 10.3)}
  {box(708, 320, 184, 62, "千葉県会議事場", ["明治13〜44年の2代目を", "外観再現した建物"], SLATE, SLATE_EDGE, "#344459", 12.6, 10.3)}
  {box(512, 392, 380, 42, "野外展示・里山散策路", ["資料館・復元竪穴住居を除き無料で散策可"], GREEN, GREEN_EDGE, "#2d5721", 12, 10.1)}

  <line x1="468" y1="274" x2="492" y2="274" stroke="{NAVY_SOFT}" stroke-width="2.2" marker-end="url(#arrow)" marker-start="url(#arrow)"/>

  {note_strip(48, 456, 864, 22, "商家の町並み・武家屋敷・農家と風土記の丘エリアを巡る野外体験博物館の全体構成です。体験演目は事前確認をおすすめします。")}
'''
    legend = [
        (WARM, WARM_EDGE, "再現建造物・文化財"),
        (ROSE, ROSE_EDGE, "舞台・水車"),
        (BLUE, BLUE_EDGE, "資料館展示"),
        (GREEN, GREEN_EDGE, "古墳群・無料散策"),
        (TEAL, TEAL_EDGE, "案内・食事・売店"),
    ]
    return svg_shell("千葉県立房総のむら", "園内2エリア 概念構成図", body, legend, "千葉県立房総のむら 公式施設案内")


DIAGRAMS = [
    {
        "area": "saitama",
        "id": "railway-museum-saitama",
        "title": "1階〜4階・屋上 5ステーション断面構成図",
        "caption": "実物車両展示・仕事・歴史・科学・未来の5つのステーションと、展望デッキ・飲食エリアの階層構成。",
        "builder": build_railway_museum_saitama,
        "official_map_url": "https://www.railway-museum.jp/map/",
        "summary": "車両・仕事・歴史・科学・未来の5つのステーションで構成され、1階の実物車両36両展示から屋上の展望デッキまで立体的に楽しめる鉄道博物館です。",
        "zones": [
            {"name": "4階・屋上", "detail": "パノラマデッキ・トレインテラス・ビューレストラン"},
            {"name": "3階", "detail": "科学ステーション・新幹線ラウンジ・歴史ステーション"},
            {"name": "2階", "detail": "鉄道ジオラマ・鉄道文化ギャラリー・シミュレータホール・日本食堂等"},
            {"name": "1階", "detail": "車両ステーション（36両）・仕事ステーション・ミニ運転列車・売店・キッズプラザ"},
        ],
        "notes": "一部シミュレータや運転体験は事前抽選・アプリ予約や別料金が必要です。最新の体験条件は公式サイトをご確認ください。",
        "source_urls": ["https://www.railway-museum.jp/map/"],
        "search_keywords": ["フロアマップ", "車両ステーション", "新幹線ラウンジ", "鉄道ジオラマ", "パノラマデッキ"],
    },
    {
        "area": "saitama",
        "id": "saitama-prefectural-museum-history-folklore",
        "title": "常設展示室 第1室〜第10室 時代別構成図",
        "caption": "旧石器時代から現代までの埼玉の歩みと美術・民俗を紹介する10室の展示流れ。",
        "builder": build_saitama_rekimin,
        "official_map_url": "https://saitama-rekimin.spec.ed.jp/tenjiannai/josetsuten",
        "summary": "前川國男氏設計の建物内に、旧石器から現代までの歴史と美術・民俗を10室に分けて展示しています。",
        "zones": [
            {"name": "第1室〜第3室", "detail": "旧石器〜弥生、古墳時代（稲荷山古墳出土品）、奈良〜南北朝（武蔵武士）"},
            {"name": "第4室〜第6室", "detail": "美術展示室、室町〜戦国時代、板碑（武士の心）"},
            {"name": "第7室〜第9室", "detail": "江戸時代（前半・後半）、明治時代〜現代"},
            {"name": "第10室・付帯施設", "detail": "民俗展示室（火とくらし）、特別展示室、講堂・講座室・ゆめ・体験ひろば"},
        ],
        "notes": "展示資料保護のため随時展示替えが行われます。撮影可否や特集展示日程は公式案内をご確認ください。",
        "source_urls": ["https://saitama-rekimin.spec.ed.jp/tenjiannai/josetsuten"],
        "search_keywords": ["常設展", "武蔵武士", "板碑", "民俗展示室", "前川國男"],
    },
    {
        "area": "kanagawa",
        "id": "cupnoodles-museum-yokohama",
        "title": "1階〜4階 展示・体験フロア断面図",
        "caption": "1階の受付・売店から2階の発明史展示、3階の手作り工房、4階の体感施設・ワールド麺ロードまでの階層構成。",
        "builder": build_cupnoodles_museum_yokohama,
        "official_map_url": "https://www.cupnoodles-museum.jp/ja/yokohama/guide/",
        "summary": "インスタントラーメンの歴史展示から、オリジナル商品づくり工房・子ども向け体感施設・世界の麺屋台まで4階層で展開する体験型ミュージアムです。",
        "zones": [
            {"name": "4階", "detail": "カップヌードルパーク（子ども向け体感遊び場）・ワールド麺ロード"},
            {"name": "3階", "detail": "マイカップヌードルファクトリー・チキンラーメンファクトリー"},
            {"name": "2階", "detail": "ヒストリーキューブ・百福シアター・百福の研究小屋・安藤百福ヒストリー"},
            {"name": "1階", "detail": "エントランスホール・総合受付・ミュージアムショップ（入店無料）"},
        ],
        "notes": "3階の手作り工房や4階アトラクションは別料金・事前予約または当日整理券制です。最新混雑状況は公式サイトをご確認ください。",
        "source_urls": [
            "https://www.cupnoodles-museum.jp/ja/yokohama/guide/",
            "https://www.cupnoodles-museum.jp/ja/yokohama/attractions/",
        ],
        "search_keywords": ["フロア構成", "マイカップヌードル", "チキンラーメン", "ヒストリーキューブ", "百福の研究小屋"],
    },
    {
        "area": "kanagawa",
        "id": "sankeien-garden",
        "title": "外苑・内苑 古建築と庭園エリア概念図",
        "caption": "四季の花と三重塔を楽しむ外苑、臨春閣などの古建築が集まる内苑、正門・三溪記念館の位置関係。",
        "builder": build_sankeien_garden,
        "official_map_url": "https://www.sankeien.or.jp/learn/facilities/",
        "summary": "国の重要文化財10棟と横浜市指定有形文化財3棟を含む17棟の古建築が、四季の草花と池泉に調和する日本庭園です。",
        "zones": [
            {"name": "外苑", "detail": "旧燈明寺三重塔・旧燈明寺本堂・旧東慶寺仏殿・旧矢箆原家住宅・鶴翔閣など"},
            {"name": "内苑", "detail": "臨春閣・聴秋閣・春草廬・月華殿・天授院・旧天瑞寺寿塔覆堂・白雲邸など"},
            {"name": "入口・展示", "detail": "正門・三溪記念館（原三溪と三溪園の資料・美術品を展示替で紹介）"},
        ],
        "notes": "古建築の内部公開は日程や有料貸出状況により異なります。起伏のある遊歩道もあるため散策時はご注意ください。",
        "source_urls": ["https://www.sankeien.or.jp/learn/facilities/"],
        "search_keywords": ["園内マップ", "外苑", "内苑", "臨春閣", "三重塔", "聴秋閣"],
    },
    {
        "area": "chiba",
        "id": "rekihaku-national-museum",
        "title": "1階・地下1階 総合展示 第1〜第6展示室 構成図",
        "caption": "先史・古代から現代まで6つの総合展示室と企画展示室・体験学習室・碑の小径の階層配置。",
        "builder": build_rekihaku_national_museum,
        "official_map_url": "https://www.rekihaku.ac.jp/information/facilities/",
        "summary": "1階に先史・古代〜近世の3展示室と講堂・売店、地下1階に民俗〜現代の3展示室と企画展示室・図書室・体験スペースを配した大規模博物館です。",
        "zones": [
            {"name": "1階", "detail": "総合案内・第1展示室（先史・古代）・第2展示室（中世）・第3展示室（近世）・講堂・レストラン・売店"},
            {"name": "地下1階", "detail": "第4展示室（民俗）・第5展示室（近代）・第6展示室（現代）・企画展示室・図書室・たいけんれきはく・碑の小径"},
            {"name": "屋外併設", "detail": "くらしの植物苑（博物館の当日半券で入苑可能）"},
        ],
        "notes": "第2展示室は2027年1月13日〜2月7日に一時閉室予定です。展示室での筆記用具は鉛筆のみ使用できます。",
        "source_urls": ["https://www.rekihaku.ac.jp/information/facilities/"],
        "search_keywords": ["フロアマップ", "第1展示室", "第6展示室", "くらしの植物苑", "たいけんれきはく"],
    },
    {
        "area": "chiba",
        "id": "boso-no-mura",
        "title": "ふるさとの技体験エリア・風土記の丘エリア 園内概念図",
        "caption": "再現された商家の町並み・武家屋敷・農家と、資料館・重要文化財建造物・古墳群の2エリア構成。",
        "builder": build_boso_no_mura,
        "official_map_url": "https://www.chiba-muse.or.jp/MURA/facility/",
        "summary": "江戸後期〜明治の房総の暮らしを再現・体験する有料エリアと、考古資料館・重要文化財・古墳群が点在する風土記の丘エリアから成ります。",
        "zones": [
            {"name": "ふるさとの技体験エリア", "detail": "商家の町並み・武家屋敷・農家・水車小屋・農村歌舞伎舞台・総合案内「総屋」・食事処「いんば」"},
            {"name": "風土記の丘エリア", "detail": "風土記の丘資料館（有料）・旧学習院初等科正堂・旧御子神家住宅・龍角寺古墳群・千葉県会議事場"},
        ],
        "notes": "風土記の丘資料館・復元竪穴住居を除く風土記の丘エリアは無料で散策できます。体験演目のスケジュールは公式サイトをご確認ください。",
        "source_urls": ["https://www.chiba-muse.or.jp/MURA/facility/"],
        "search_keywords": ["館内マップ", "商家の町並み", "武家屋敷", "風土記の丘資料館", "龍角寺古墳群"],
    },
]


def validate_svg_no_ascii_letters(svg_text: str, svg_id: str) -> None:
    root = ET.fromstring(svg_text)
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            txt = "".join(elem.itertext())
            if re.search(r"[A-Za-z]", txt):
                raise ValueError(f"SVG {svg_id} の <{tag}> に英字が含まれています: {txt!r}")


def main() -> int:
    by_area: dict[str, dict] = {}
    for spec in DIAGRAMS:
        area = spec["area"]
        fid = spec["id"]
        svg_text = spec["builder"]()
        validate_svg_no_ascii_letters(svg_text, fid)

        out_dir = BASE_DIR / "assets" / "diagrams" / area / fid
        out_dir.mkdir(parents=True, exist_ok=True)
        out_svg = out_dir / "layout.svg"
        out_svg.write_text(svg_text, encoding="utf-8")

        rel_src = f"assets/diagrams/{area}/{fid}/layout.svg"
        by_area.setdefault(area, {})[fid] = {
            "diagrams": [
                {
                    "src": rel_src,
                    "title": spec["title"],
                    "alt": f"{spec['title']}（公式案内に基づく純日本語の概念構成図）",
                    "caption": spec["caption"],
                    "credit": "Ban.Tai Education Design 作成（公式案内をもとにした概念図）",
                    "official_map_url": spec["official_map_url"],
                }
            ],
            "floor_guide": {
                "summary": spec["summary"],
                "official_map_url": spec["official_map_url"],
                "zones": spec["zones"],
                "notes": spec["notes"],
                "verified_at": VERIFIED_AT,
                "source_urls": spec["source_urls"],
            },
            "search_keywords": spec["search_keywords"],
        }
        print(f"生成OK: {rel_src} ({len(svg_text.encode('utf-8')):,} bytes)")

    for area, reg in by_area.items():
        reg_path = BASE_DIR / "data" / "areas" / area / "diagrams_registry.json"
        reg_path.parent.mkdir(parents=True, exist_ok=True)
        reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"レジストリ出力OK: {reg_path} ({len(reg)}施設)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
