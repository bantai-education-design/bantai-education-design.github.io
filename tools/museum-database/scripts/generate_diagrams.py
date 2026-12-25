#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主要13施設の純日本語SVG構成図・配置図・見学動線図と
diagrams_registry.json を生成するスクリプト。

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
DIAG_DIR = BASE_DIR / "assets" / "diagrams" / "tokyo"
REG_PATH = BASE_DIR / "data" / "areas" / "tokyo" / "diagrams_registry.json"

VERIFIED_AT = "2026-12-24"
FONT = "Noto Sans JP, Hiragino Kaku Gothic ProN, Yu Gothic, Meiryo, sans-serif"
SERIF = "Noto Serif JP, Hiragino Mincho ProN, Yu Mincho, serif"

FOOTER_DISCLAIMER = "※公式案内に基づく概念構成図です。最新・詳細な館内配置は公式フロアマップをご確認ください。"

NAVY = "#132642"
NAVY_SOFT = "#233f6b"
GOLD = "#c9a66a"
GOLD_LIGHT = "#fbf6e3"
PAPER = "#faf8f3"
PAPER_EDGE = "#d7ccb8"
TEXT = "#1b2432"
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
        # 概算幅（日本語1文字=12.5px + 余白）
        lx += 24 + int(sum(12.2 if ord(c) > 127 else 7.2 for c in label)) + 20

    sub_w = max(140, int(sum(13.5 if ord(c) > 127 else 8.2 for c in subtitle)) + 28)
    sub_x = 932 - sub_w

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 560" width="960" height="560" role="img" aria-label="{esc(title)} {esc(subtitle)}">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{NAVY_SOFT}"/>
    </marker>
    <marker id="arrowGold" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#9c7224"/>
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
    title_size: float = 14,
    line_size: float = 11.2,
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
        bw = max(28, len(badge) * 11.5 + 14)
        parts.append(f'<rect x="{x + 8}" y="{y + 7}" width="{bw}" height="20" rx="10" fill="{badge_fill}"/>')
        parts.append(
            f'<text class="t-ui" x="{x + 8 + bw / 2:.1f}" y="{y + 21}" text-anchor="middle" font-size="10.8" font-weight="700" fill="#ffffff">{esc(badge)}</text>'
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


def compass(cx: float, cy: float) -> str:
    return f'''<g transform="translate({cx},{cy})">
    <circle r="19" fill="#ffffff" stroke="{PAPER_EDGE}" stroke-width="1.3"/>
    <polygon points="0,-14 -4.5,0 4.5,0" fill="{NAVY}"/>
    <polygon points="0,14 -4.5,0 4.5,0" fill="#cfd6e2"/>
    <text class="t-ui" x="0" y="-22" text-anchor="middle" font-size="10.5" font-weight="700" fill="{NAVY}">北</text>
  </g>'''


def note_strip(x: float, y: float, w: float, h: float, text: str) -> str:
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.2"/>
  <text class="t-ui" x="{x + 12}" y="{y + h / 2 + 4.2:.1f}" font-size="11.2" fill="#5e430b">{esc(text)}</text>'''


def build_tokyo_national_museum() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#f3f1ea" stroke="{PAPER_EDGE}" stroke-width="1.2"/>
  {compass(898, 122)}

  <!-- 北側庭園・茶室 -->
  {box(250, 102, 430, 62, "本館北側庭園・茶室5棟", ["季節の草花と庭園散策・茶室群を望む"], GREEN, GREEN_EDGE, "#2d5721", 13.5, 11)}

  <!-- 屋外展示・資料館 -->
  {box(56, 126, 166, 98, "資料館", ["東洋・日本美術の", "研究資料（西門・東口側）"], SLATE, SLATE_EDGE, "#344459", 13.5, 11)}

  <!-- 平成館 -->
  {box(56, 250, 198, 124, "平成館", ["1階：考古展示室", "2階：特別展専用", "（ラウンジ・企画展示）"], BLUE, BLUE_EDGE, "#19436e", 15, 11.2, badge="考古・特別展", badge_fill=BLUE_EDGE)}

  <!-- 本館 -->
  {box(294, 190, 342, 146, "本館（日本ギャラリー）", ["2階：日本美術の流れ（時代別展示）", "1階：彫刻・陶磁・刀剣・書画など", "分野別の展示室・特別室"], WARM, WARM_EDGE, "#6c4213", 16.5, 11.5, badge="常設展示の中心", badge_fill="#9c6b2d")}

  <!-- 池 -->
  <ellipse cx="465" cy="368" rx="108" ry="24" fill="{WATER}" stroke="{WATER_EDGE}" stroke-width="1.3"/>
  <text class="t-ui" x="465" y="372" text-anchor="middle" font-size="11.2" font-weight="700" fill="#21537a">前庭の池・広場</text>

  <!-- 法隆寺宝物館 -->
  {box(56, 392, 198, 70, "法隆寺宝物館", ["法隆寺献納宝物／1階に食事処"], WARM, WARM_EDGE, "#6c4213", 13.5, 10.6)}

  <!-- 表慶館 -->
  {box(276, 398, 150, 64, "表慶館（重要文化財）", ["※催し物開催時のみ開館"], SLATE, SLATE_EDGE, "#475569", 11.8, 10, dash="5,4")}

  <!-- 東洋館 -->
  {box(676, 196, 224, 150, "東洋館（アジアギャラリー）", ["中国・朝鮮・東南アジア・", "インド・西域などの美術", "（別棟にレストラン等）"], ROSE, ROSE_EDGE, "#6c2345", 14.5, 11.2, badge="東洋美術", badge_fill=ROSE_EDGE)}

  <!-- 黒田記念館 -->
  {box(714, 386, 186, 76, "黒田記念館（別敷地）", ["黒田清輝作品を公開", "別館に喫茶施設"], ROSE, ROSE_EDGE, "#6c2345", 13, 10.6)}

  <!-- 正門プラザ -->
  {box(446, 404, 240, 58, "正門プラザ（入口）", ["券売所・総合案内・授乳室"], GOLD_LIGHT, GOLD, "#694a0e", 13.5, 10.8, sw=2)}

  <!-- 屋外展示注記 -->
  {box(676, 102, 190, 66, "屋外展示", ["黒門・校倉・灯籠など", "構内各所に点在"], GREEN, GREEN_EDGE, "#2d5721", 12.8, 10.4)}

  <!-- 動線 -->
  <line x1="566" y1="404" x2="515" y2="390" stroke="{NAVY_SOFT}" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="360" y1="368" x2="254" y2="328" stroke="{NAVY_SOFT}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <line x1="570" y1="360" x2="676" y2="300" stroke="{NAVY_SOFT}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <line x1="465" y1="190" x2="465" y2="165" stroke="{GREEN_EDGE}" stroke-width="1.6" marker-end="url(#arrow)"/>
  <line x1="636" y1="262" x2="676" y2="262" stroke="{NAVY_SOFT}" stroke-width="1.5" stroke-dasharray="4,3"/>
  '''
    return svg_shell(
        "東京国立博物館",
        "構内建物 概念配置図",
        body,
        [
            (WARM, WARM_EDGE, "日本・宝物展示館"),
            (BLUE, BLUE_EDGE, "考古・特別展"),
            (ROSE, ROSE_EDGE, "東洋・黒田記念"),
            (GREEN, GREEN_EDGE, "庭園・屋外展示"),
            (SLATE, SLATE_EDGE, "資料館・休館棟"),
        ],
        "東京国立博物館 館内マップ",
    )


def build_edo_tokyo_open_air() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#eef4ea" stroke="{GREEN_EDGE}" stroke-width="1.2"/>
  {compass(896, 120)}

  <!-- 西ゾーン -->
  <rect x="44" y="102" width="290" height="320" rx="10" fill="#e6eff6" stroke="{BLUE_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="189" y="128" text-anchor="middle" font-size="15.5" font-weight="700" fill="#18436d">西ゾーン（住宅と茅葺き民家）</text>
  {box(62, 144, 122, 54, "常盤台写真場", ["郊外の写真館"], "#ffffff", BLUE_EDGE, NAVY, 12, 10.2)}
  {box(196, 144, 122, 54, "三井八郎右衞門邸", ["和洋併置の邸宅"], "#ffffff", BLUE_EDGE, NAVY, 11.4, 10.2)}
  {box(62, 210, 122, 54, "前川國男邸", ["近代建築家の自邸"], "#ffffff", BLUE_EDGE, NAVY, 12, 10.2)}
  {box(196, 210, 122, 54, "田園調布の家", ["大川邸・全室洋間"], "#ffffff", BLUE_EDGE, NAVY, 11.8, 10.2)}
  {box(62, 276, 122, 54, "小出邸", ["西洋風住宅"], "#ffffff", BLUE_EDGE, NAVY, 12, 10.2)}
  {box(196, 276, 122, 54, "デ・ラランデ邸", ["3階建洋館・喫茶"], "#ffffff", BLUE_EDGE, NAVY, 11.4, 10.2)}
  {box(62, 342, 256, 62, "茅葺き民家・高倉群", ["吉野家（農家）・綱島家（農家）", "奄美の高倉・八王子千人同心組頭の家"], GREEN, GREEN_EDGE, "#274c1d", 12, 10.2)}

  <!-- センターゾーン -->
  <rect x="352" y="102" width="256" height="320" rx="10" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.8"/>
  <text class="t-ui" x="480" y="128" text-anchor="middle" font-size="15.5" font-weight="700" fill="#6b4a0d">センターゾーン（入口・歴史建築）</text>
  {box(374, 142, 212, 66, "旧自証院霊屋", ["江戸初期の廟建築"], "#ffffff", WARM_EDGE, "#6b4212", 13.2, 10.5)}
  {box(374, 222, 212, 66, "高橋是清邸・会水庵", ["和風邸宅と庭園・茶室"], "#ffffff", WARM_EDGE, "#6b4212", 12.8, 10.5)}
  {box(374, 302, 212, 106, "ビジターセンター", ["旧光華殿（正面出入口）", "案内・導入展示・展示室", "図書・売店・喫茶"], "#fff9e6", "#9e741f", NAVY, 13.8, 10.4, sw=2, badge="園内入口", badge_fill="#9e741f")}

  <!-- 東ゾーン -->
  <rect x="626" y="102" width="290" height="320" rx="10" fill="#f7ebe4" stroke="#a6644a" stroke-width="1.6"/>
  <text class="t-ui" x="771" y="128" text-anchor="middle" font-size="15.5" font-weight="700" fill="#70341e">東ゾーン（下町中通りと商店）</text>
  {box(644, 144, 254, 62, "子宝湯・万徳旅館", ["銭湯建築と昔ながらの旅館"], "#ffffff", "#a6644a", "#70341e", 13, 10.6)}
  {box(644, 220, 122, 60, "丸二商店", ["銅板葺の荒物屋"], "#ffffff", "#a6644a", "#70341e", 12.4, 10.2)}
  {box(776, 220, 122, 60, "植村邸・商店群", ["看板建築の通り"], "#ffffff", "#a6644a", "#70341e", 12, 10.2)}
  {box(644, 294, 122, 54, "万世橋交番", ["明治期の交番"], "#ffffff", "#a6644a", "#70341e", 12, 10.2)}
  {box(776, 294, 122, 54, "天明家（農家）", ["格式ある農家"], "#ffffff", "#a6644a", "#70341e", 11.8, 10.2)}
  {box(644, 360, 254, 44, "下町中通り・東の広場", ["往時の街並み再現と催事空間"], WARM, WARM_EDGE, "#694112", 12.2, 10.2)}

  <!-- 東西連絡 -->
  <line x1="334" y1="262" x2="352" y2="262" stroke="{NAVY_SOFT}" stroke-width="2.4" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="608" y1="262" x2="626" y2="262" stroke="{NAVY_SOFT}" stroke-width="2.4" marker-start="url(#arrow)" marker-end="url(#arrow)"/>

  {note_strip(44, 434, 872, 36, "見どころの回り方：正面のビジターセンター（旧光華殿）から、西側の住宅・民家群と東側の下町中通りへ左右に巡れます（屋外徒歩中心）。")}
  '''
    return svg_shell(
        "江戸東京たてもの園",
        "園内3ゾーン 復元建造物配置図",
        body,
        [
            ("#e6eff6", BLUE_EDGE, "西ゾーン（住宅・民家）"),
            (GOLD_LIGHT, GOLD, "センター（入口・歴史）"),
            ("#f7ebe4", "#a6644a", "東ゾーン（下町・商店）"),
            (GREEN, GREEN_EDGE, "茅葺き民家・緑地"),
        ],
        "江戸東京たてもの園 公式復元建造物案内",
    )


def build_teien_art_museum() -> str:
    body = f'''
  <!-- 上段左：本館1階 -->
  <rect x="28" y="84" width="320" height="198" rx="10" fill="{WARM}" stroke="{WARM_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="188" y="106" text-anchor="middle" font-size="14" font-weight="700" fill="#6b4212">本館1階（旧朝香宮邸・公的空間）</text>
  {box(40, 116, 94, 44, "玄関・受付", [], "#fff", WARM_EDGE, NAVY, 11.4, 9.5, rx=5)}
  {box(142, 116, 96, 44, "第一応接室", ["次室・小客室"], "#fff", WARM_EDGE, NAVY, 11.2, 9.4, rx=5)}
  {box(246, 116, 90, 44, "大広間", ["階段で2階へ"], "#fff", WARM_EDGE, NAVY, 11.4, 9.4, rx=5)}
  {box(40, 168, 96, 52, "大客室", ["装飾ガラス"], "#fff", WARM_EDGE, NAVY, 11.8, 9.6, rx=5)}
  {box(144, 168, 96, 52, "大食堂", ["小食堂に隣接"], "#fff", WARM_EDGE, NAVY, 11.8, 9.6, rx=5)}
  {box(248, 168, 88, 52, "喫煙室", ["新館連絡口"], "#fff", WARM_EDGE, NAVY, 11.4, 9.4, rx=5)}
  {box(40, 228, 296, 42, "案内・設備", ["案内室・手荷物保管室・救護室・授乳室"], GOLD_LIGHT, GOLD, "#66490e", 11, 9.6, rx=5)}

  <!-- 上段中央：本館2階 -->
  <rect x="364" y="84" width="320" height="198" rx="10" fill="{BLUE}" stroke="{BLUE_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="524" y="106" text-anchor="middle" font-size="14" font-weight="700" fill="#1b436e">本館2階（私的居住空間・各居室）</text>
  {box(376, 116, 92, 44, "二階広間", ["第一階段"], "#fff", BLUE_EDGE, NAVY, 11.2, 9.4, rx=5)}
  {box(476, 116, 96, 44, "書斎・書庫", ["合の間"], "#fff", BLUE_EDGE, NAVY, 11.2, 9.4, rx=5)}
  {box(580, 116, 92, 44, "北の間", ["第二階段"], "#fff", BLUE_EDGE, NAVY, 11.4, 9.4, rx=5)}
  {box(376, 168, 98, 52, "若宮居間", ["若宮寝室"], "#fff", BLUE_EDGE, NAVY, 11.4, 9.6, rx=5)}
  {box(482, 168, 94, 52, "殿下居間", ["寝室・第一浴室"], "#fff", BLUE_EDGE, NAVY, 11.4, 9.4, rx=5)}
  {box(584, 168, 88, 52, "姫宮居間", ["姫宮寝室"], "#fff", BLUE_EDGE, NAVY, 11.4, 9.4, rx=5)}
  {box(376, 228, 296, 42, "妃殿下居間・寝室・ベランダ", ["南面の窓辺から庭園を望む構成"], "#fff", BLUE_EDGE, "#1b436e", 11.2, 9.6, rx=5)}

  <!-- 上段右：本館3階 -->
  <rect x="700" y="84" width="232" height="198" rx="10" fill="{TEAL}" stroke="{TEAL_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="816" y="106" text-anchor="middle" font-size="14" font-weight="700" fill="#1e564e">本館3階</text>
  {box(718, 126, 196, 96, "ウインターガーデン", ["邸宅最上階にある", "温室空間", "（公開範囲は展示により変更）"], "#ffffff", TEAL_EDGE, "#1e564e", 13.5, 10.2)}
  {box(718, 232, 196, 38, "階段移動", ["段差・階段が多い構造"], GOLD_LIGHT, GOLD, "#66490e", 11, 9.5, rx=5)}

  <!-- 下段左：新館 -->
  <rect x="28" y="302" width="460" height="132" rx="10" fill="{ROSE}" stroke="{ROSE_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="258" y="325" text-anchor="middle" font-size="14" font-weight="700" fill="#6b2546">新館（現代の展示棟・連絡通路で本館と接続）</text>
  {box(44, 338, 134, 80, "展示室1", ["企画展の主要展示"], "#fff", ROSE_EDGE, NAVY, 13, 10.2)}
  {box(191, 338, 134, 80, "展示室2", ["映像・現代作品等"], "#fff", ROSE_EDGE, NAVY, 13, 10.2)}
  {box(338, 338, 134, 80, "ロビー・店舗", ["売店・喫茶", "休憩スペース"], "#fff", ROSE_EDGE, NAVY, 12.6, 10.2)}

  <!-- 下段右：敷地・庭園 -->
  <rect x="506" y="302" width="426" height="132" rx="10" fill="{GREEN}" stroke="{GREEN_EDGE}" stroke-width="1.6"/>
  <text class="t-ui" x="719" y="325" text-anchor="middle" font-size="14" font-weight="700" fill="#2c5520">敷地・庭園構成</text>
  {box(522, 338, 124, 80, "芝庭・西洋庭園", ["本館南側・西側"], "#fff", GREEN_EDGE, "#2c5520", 11.8, 10)}
  {box(658, 338, 124, 80, "日本庭園・茶室", ["静かな池泉庭園"], "#fff", GREEN_EDGE, "#2c5520", 11.8, 10)}
  {box(794, 338, 122, 80, "正門・券売所", ["食事処（休業注意）"], "#fff", GREEN_EDGE, "#2c5520", 11.6, 10)}

  <!-- 連絡矢印 -->
  <polyline points="336,194 344,194 344,292 258,292 258,302" fill="none" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)" stroke-dasharray="5,3"/>
  <line x1="348" y1="184" x2="364" y2="184" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="684" y1="184" x2="700" y2="184" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>

  {note_strip(28, 448, 904, 34, "※2026年12月時点の公式案内で、庭園は2027年3月末まで改修工事中、食事処も休業予定の掲示があります。訪問前に公式サイトでご確認ください。")}
  '''
    return svg_shell(
        "東京都庭園美術館",
        "本館各階・新館・庭園 部屋割り図",
        body,
        [
            (WARM, WARM_EDGE, "本館1階（応接・食堂）"),
            (BLUE, BLUE_EDGE, "本館2階（居室・寝室）"),
            (TEAL, TEAL_EDGE, "本館3階（温室）"),
            (ROSE, ROSE_EDGE, "新館（展示室・売店）"),
            (GREEN, GREEN_EDGE, "庭園・敷地"),
        ],
        "東京都庭園美術館 公式フロアマップ",
    )


def build_nmwa() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#f2f3f5" stroke="{PAPER_EDGE}" stroke-width="1.2"/>
  {compass(894, 122)}

  <!-- 前庭 -->
  {box(52, 378, 856, 86, "前庭（屋外彫刻展示・無料エリア）", ["ロダンの彫刻作品群などを屋外鑑賞／前庭地下に企画展示館の展示室を配置"], GREEN, GREEN_EDGE, "#2c5420", 15, 11.2)}

  <!-- 企画展示館（地下） -->
  {box(52, 232, 224, 128, "企画展示館", ["前庭地下の企画展示室と", "本館西側の地上棟で構成", "大規模な特別展などを開催"], BLUE, BLUE_EDGE, "#19436e", 14.5, 11, badge="特別展棟", badge_fill=BLUE_EDGE)}

  <!-- 本館 -->
  {box(306, 130, 300, 222, "本館（世界文化遺産・1959年）", ["設計：ル・コルビュジエ", "1階：彫刻と中庭を囲む吹抜け", "（19世紀ホール）", "2階：14〜18世紀の絵画など", "（無限成長美術館の発想）"], WARM, WARM_EDGE, "#6c4213", 15, 11.2, badge="歴史建築・常設展", badge_fill="#9c6b2d")}

  <!-- 新館 -->
  {box(636, 130, 240, 222, "新館（1979年増築）", ["中庭を囲む正方形の平面", "松方コレクションを中心に", "19〜20世紀の美術を展示", "版画・素描・小企画展示室を", "含む多彩な常設構成"], ROSE, ROSE_EDGE, "#6c2345", 14.5, 11.2, badge="近現代美術・版画", badge_fill=ROSE_EDGE)}

  <!-- 接続通路・自由空間 -->
  <line x1="606" y1="240" x2="636" y2="240" stroke="{NAVY_SOFT}" stroke-width="2.4" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="276" y1="296" x2="306" y2="296" stroke="{NAVY_SOFT}" stroke-width="2.2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="456" y1="378" x2="456" y2="352" stroke="#9c7224" stroke-width="2.4" marker-end="url(#arrowGold)"/>

  <!-- 自由エリア帯 -->
  {box(306, 102, 570, 22, "自由利用エリア（本館ロビー・19世紀ホール・喫茶・売店）", [], GOLD_LIGHT, GOLD, "#66480d", 10.6, 9, rx=4, sw=1)}

  <!-- 入口ラベル -->
  <text class="t-ui" x="480" y="369" text-anchor="middle" font-size="11" font-weight="700" fill="#6b4a0d">入口</text>
  <text class="t-ui" x="621" y="228" text-anchor="middle" font-size="10.2" fill="{NAVY_SOFT}">連絡</text>
  <text class="t-ui" x="291" y="284" text-anchor="middle" font-size="10.2" fill="{NAVY_SOFT}">連絡</text>
  '''
    return svg_shell(
        "国立西洋美術館",
        "本館・新館・企画展示館 構成図",
        body,
        [
            (WARM, WARM_EDGE, "本館（世界文化遺産）"),
            (ROSE, ROSE_EDGE, "新館（19〜20世紀）"),
            (BLUE, BLUE_EDGE, "企画展示館"),
            (GREEN, GREEN_EDGE, "前庭（屋外彫刻）"),
            (GOLD_LIGHT, GOLD, "自由利用エリア"),
        ],
        "国立西洋美術館 公式フロアプラン",
    )


def build_kahaku() -> str:
    # 日本館（左）・地球館（右）の階別断面図
    jp_floors = [
        ("3階", "日本列島の生い立ち（北）", "日本列島の素顔（南）", GREEN, GREEN_EDGE),
        ("2階", "日本人と自然（北）", "生き物たちの日本列島（南）", GREEN, GREEN_EDGE),
        ("1階", "企画展示室（北）／中央ホール", "自然を見る技（南）", WARM, WARM_EDGE),
        ("地下1階", "全天周シアター（北）／振子", "売店（南）", SLATE, SLATE_EDGE),
    ]
    gl_floors = [
        ("屋上", "薬草園・展望デッキ", GREEN, GREEN_EDGE, ""),
        ("3階", "親と子のたんけん広場・大地を駆ける生命", WARM, WARM_EDGE, ""),
        ("2階", "科学技術で地球を探る（※一部改修中）", BLUE, BLUE_EDGE, ""),
        ("中2階", "科学技術の偉人たち", BLUE, BLUE_EDGE, ""),
        ("1階", "地球史・地球の多様な生き物たち", TEAL, TEAL_EDGE, ""),
        ("地下1階", "恐竜の謎を探る／特別展示室", ROSE, ROSE_EDGE, ""),
        ("地下2階", "誕生と絶滅の不思議・人類の進化", ROSE, ROSE_EDGE, ""),
        ("地下3階", "自然のしくみを探る（※2026年9月〜改修閉鎖中）", SLATE, SLATE_EDGE, "5,3"),
    ]
    parts = [
        f'<rect x="28" y="84" width="430" height="398" rx="10" fill="#fbf7ee" stroke="{WARM_EDGE}" stroke-width="1.6"/>',
        f'<text class="t-ui" x="243" y="110" text-anchor="middle" font-size="16" font-weight="700" fill="#6b4212">日本館（重要文化財・北翼／南翼）</text>',
        f'<text class="t-ui" x="243" y="129" text-anchor="middle" font-size="11" fill="{SUB}">日本の自然・列島形成・人との関わりを学ぶ</text>',
    ]
    fy = 148
    for fl, north, south, fill, stroke in jp_floors:
        parts.append(f'<rect x="44" y="{fy}" width="54" height="68" rx="6" fill="{NAVY}"/>')
        parts.append(f'<text class="t-ui" x="71" y="{fy + 38}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">{fl}</text>')
        parts.append(box(106, fy, 166, 68, north.split("（")[0], [f"（{north.split('（')[1]}" if "（" in north else ""], fill, stroke, TEXT, 11.4, 9.8, rx=6))
        parts.append(box(278, fy, 164, 68, south.split("（")[0], [f"（{south.split('（')[1]}" if "（" in south else ""], fill, stroke, TEXT, 11.4, 9.8, rx=6))
        fy += 79

    parts.extend([
        f'<rect x="486" y="84" width="446" height="398" rx="10" fill="#f1f6fb" stroke="{BLUE_EDGE}" stroke-width="1.6"/>',
        f'<text class="t-ui" x="709" y="110" text-anchor="middle" font-size="16" font-weight="700" fill="#18436d">地球館（地下3階〜屋上・全8層）</text>',
        f'<text class="t-ui" x="709" y="129" text-anchor="middle" font-size="11" fill="{SUB}">地球生命史・恐竜・人類進化・科学技術の歩み</text>',
    ])
    gy = 144
    for fl, label, fill, stroke, dash in gl_floors:
        parts.append(f'<rect x="500" y="{gy}" width="56" height="35" rx="5" fill="{BLUE_EDGE}"/>')
        parts.append(f'<text class="t-ui" x="528" y="{gy + 22}" text-anchor="middle" font-size="11.2" font-weight="700" fill="#fff">{fl}</text>')
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'<rect x="562" y="{gy}" width="356" height="35" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{dash_attr}/>')
        parts.append(f'<text class="t-ui" x="574" y="{gy + 22}" font-size="11.3" font-weight="700" fill="{TEXT}">{esc(label)}</text>')
        gy += 41

    # 連絡通路
    parts.append(f'<rect x="458" y="256" width="28" height="38" rx="4" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.3"/>')
    parts.append(f'<text class="t-ui" x="472" y="279" text-anchor="middle" font-size="9.5" font-weight="700" fill="#6b4a0e">連絡</text>')

    return svg_shell(
        "国立科学博物館",
        "日本館・地球館 階別構成図",
        "\n  ".join(parts),
        [
            (GREEN, GREEN_EDGE, "日本・自然・屋上"),
            (WARM, WARM_EDGE, "歴史・親子体験"),
            (BLUE, BLUE_EDGE, "科学技術"),
            (ROSE, ROSE_EDGE, "恐竜・人類進化"),
            (SLATE, SLATE_EDGE, "改修閉鎖・設備"),
        ],
        "国立科学博物館 公式館内ガイド",
    )


def build_tamarokuto() -> str:
    body = f'''
  <!-- 中央：大型ドーム -->
  <circle cx="480" cy="236" r="88" fill="#162d4e" stroke="{GOLD}" stroke-width="3"/>
  <text class="t-ui" x="480" y="220" text-anchor="middle" font-size="13" font-weight="700" fill="#f3e09f">プラネタリウムドーム</text>
  <text class="t-head" x="480" y="248" text-anchor="middle" font-size="18.5" fill="#ffffff">サイエンスエッグ</text>
  <text class="t-ui" x="480" y="272" text-anchor="middle" font-size="11.2" fill="#d9e5f5">2階入口・定員220人</text>

  <!-- 5つの展示室（概念配置：正確な階割りは未推測） -->
  {box(44, 102, 232, 92, "展示室1：チャレンジの部屋", ["光・電気・力など", "体験型の科学展示"], WARM, WARM_EDGE, "#6c4213", 13.5, 11)}
  {box(44, 212, 232, 92, "展示室2：からだの部屋", ["人の体のつくりと", "感覚・健康を調べる"], ROSE, ROSE_EDGE, "#6b2345", 13.5, 11)}
  {box(44, 322, 232, 92, "展示室3：しくみの部屋", ["身近な機械・都市・", "暮らしを支える技術"], BLUE, BLUE_EDGE, "#1a436d", 13.5, 11)}
  {box(684, 102, 232, 92, "展示室4：自然の部屋", ["武蔵野の生き物と", "地域の自然環境"], GREEN, GREEN_EDGE, "#2d5721", 13.5, 11)}
  {box(684, 212, 232, 92, "展示室5：地球の部屋", ["鉱物・地層・化石と", "地球の営み"], TEAL, TEAL_EDGE, "#1e564e", 13.5, 11)}
  {box(684, 322, 232, 92, "館庭（屋外）", ["草花や自然観察の場"], GREEN, GREEN_EDGE, "#2d5721", 13.5, 11)}

  <!-- 接続線 -->
  <line x1="276" y1="148" x2="404" y2="196" stroke="{NAVY_SOFT}" stroke-width="1.4" stroke-dasharray="4,3"/>
  <line x1="276" y1="258" x2="392" y2="242" stroke="{NAVY_SOFT}" stroke-width="1.4" stroke-dasharray="4,3"/>
  <line x1="276" y1="368" x2="412" y2="288" stroke="{NAVY_SOFT}" stroke-width="1.4" stroke-dasharray="4,3"/>
  <line x1="684" y1="148" x2="556" y2="196" stroke="{NAVY_SOFT}" stroke-width="1.4" stroke-dasharray="4,3"/>
  <line x1="684" y1="258" x2="568" y2="242" stroke="{NAVY_SOFT}" stroke-width="1.4" stroke-dasharray="4,3"/>

  <!-- 吹抜け・階別メモ（公式記事確認分のみ） -->
  {box(306, 354, 348, 60, "吹抜け展示（ボイジャー実物大模型）", ["地下1階から見上げ・2階空間から水平観察"], GOLD_LIGHT, GOLD, "#694a0e", 12.6, 10.6)}

  {box(44, 430, 276, 52, "地下1階", ["入口・催事ホール・売店付近"], SLATE, SLATE_EDGE, NAVY, 12.5, 10.4)}
  {box(342, 430, 276, 52, "2階", ["科学学習室・図書・休憩・喫茶"], SLATE, SLATE_EDGE, NAVY, 12.5, 10.4)}
  {box(640, 430, 276, 52, "3階（車いす観覧席）", ["※各展示室の最新階割りは現地案内参照"], SLATE, SLATE_EDGE, NAVY, 12, 10)}
  '''
    return svg_shell(
        "多摩六都科学館",
        "5つの展示室・ドーム 概念構成図",
        body,
        [
            ("#162d4e", GOLD, "プラネタリウム"),
            (WARM, WARM_EDGE, "体験・からだ・しくみ"),
            (GREEN, GREEN_EDGE, "自然・地球・館庭"),
            (GOLD_LIGHT, GOLD, "吹抜け象徴展示"),
            (SLATE, SLATE_EDGE, "主な館内設備"),
        ],
        "多摩六都科学館 公式案内",
    )


def build_ueno_zoo() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#eff5ec" stroke="{GREEN_EDGE}" stroke-width="1.2"/>
  {compass(894, 120)}

  <!-- 東園 -->
  <rect x="44" y="102" width="388" height="318" rx="10" fill="#e6f0e1" stroke="{GREEN_EDGE}" stroke-width="1.7"/>
  <text class="t-ui" x="238" y="128" text-anchor="middle" font-size="16" font-weight="700" fill="#2c5520">東園（表門・森と丘の動物たち）</text>
  {box(62, 144, 168, 62, "ゾウのすむ森", ["アジアゾウの展示群"], "#fff", GREEN_EDGE, NAVY, 12.6, 10.4)}
  {box(246, 144, 168, 62, "ゴリラ・トラのすむ森", ["森の生態再現エリア"], "#fff", GREEN_EDGE, NAVY, 12.2, 10.2)}
  {box(62, 220, 168, 62, "クマたちの丘", ["ツキノワグマ・ヒグマ等"], "#fff", GREEN_EDGE, NAVY, 12.4, 10.2)}
  {box(246, 220, 168, 62, "ホッキョクグマと", ["アザラシの海"], "#fff", BLUE_EDGE, "#1a436d", 12, 11.2)}
  {box(62, 296, 168, 56, "日本の動物・夜の森", ["国内固有種・夜行性"], "#fff", GREEN_EDGE, NAVY, 12, 10.2)}
  {box(246, 296, 168, 56, "バク・歴史的建造物", ["五重塔（旧寛永寺）等"], WARM, WARM_EDGE, "#6c4213", 11.8, 10)}
  {box(128, 364, 220, 44, "表門（正門・上野公園側）", ["主な入園口"], GOLD_LIGHT, GOLD, "#694a0e", 12.2, 10, sw=1.8)}

  <!-- 接続（いそっぷ橋＋シャトルバス） -->
  <rect x="444" y="182" width="72" height="156" rx="8" fill="{GOLD_LIGHT}" stroke="{GOLD}" stroke-width="1.8"/>
  <text class="t-ui" x="480" y="218" text-anchor="middle" font-size="11.5" font-weight="700" fill="#6b4a0d">いそっぷ</text>
  <text class="t-ui" x="480" y="236" text-anchor="middle" font-size="11.5" font-weight="700" fill="#6b4a0d">橋</text>
  <line x1="454" y1="260" x2="506" y2="260" stroke="{GOLD}" stroke-width="1.2"/>
  <text class="t-ui" x="480" y="286" text-anchor="middle" font-size="10.2" font-weight="700" fill="#6b4a0d">園内バス</text>
  <text class="t-ui" x="480" y="303" text-anchor="middle" font-size="9.6" fill="#6b4a0d">約300</text>
  <text class="t-ui" x="480" y="317" text-anchor="middle" font-size="9.6" fill="#6b4a0d">メートル</text>
  <line x1="432" y1="226" x2="444" y2="226" stroke="{NAVY_SOFT}" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="516" y1="226" x2="528" y2="226" stroke="{NAVY_SOFT}" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>

  <!-- 西園 -->
  <rect x="528" y="102" width="388" height="318" rx="10" fill="#e6f2f5" stroke="{TEAL_EDGE}" stroke-width="1.7"/>
  <text class="t-ui" x="722" y="128" text-anchor="middle" font-size="16" font-weight="700" fill="#1e564e">西園（不忍池北側・ふれあいと草原）</text>
  {box(546, 144, 168, 62, "パンダのもり", ["ジャイアントパンダエリア"], "#fff", TEAL_EDGE, "#1e564e", 12.6, 10.2)}
  {box(730, 144, 168, 62, "キリン・カバ・サイ", ["ハシビロコウなど"], "#fff", TEAL_EDGE, "#1e564e", 12.2, 10.2)}
  {box(546, 220, 168, 62, "小獣館・アイアイの森", ["小型哺乳類と夜行性"], "#fff", TEAL_EDGE, "#1e564e", 12, 10.2)}
  {box(730, 220, 168, 62, "両生爬虫類館", ["屋内展示館"], "#fff", BLUE_EDGE, "#1a436d", 12.4, 10.2)}
  {box(546, 296, 352, 56, "子ども動物園すてっぷ", ["動物とのふれあい・学びの広場"], WARM, WARM_EDGE, "#6c4213", 12.8, 10.4)}
  {box(546, 364, 168, 44, "弁天門（不忍池側）", ["入園口"], GOLD_LIGHT, GOLD, "#694a0e", 11.4, 9.8, sw=1.8)}
  {box(730, 364, 168, 44, "池之端門（根津側）", ["入園口"], GOLD_LIGHT, GOLD, "#694a0e", 11.4, 9.8, sw=1.8)}

  {note_strip(44, 434, 872, 36, "移動のポイント：東園（動物医療センター前）と西園（いそっぷ橋下）の間は徒歩のほか無料連絡バスも運行。展示動物の公開状況は公式案内を確認。")}
  '''
    return svg_shell(
        "恩賜上野動物園",
        "東園・西園 園内エリア配置図",
        body,
        [
            ("#e6f0e1", GREEN_EDGE, "東園エリア"),
            ("#e6f2f5", TEAL_EDGE, "西園エリア"),
            (WARM, WARM_EDGE, "歴史建造物・ふれあい"),
            (GOLD_LIGHT, GOLD, "入園門・連絡ルート"),
        ],
        "恩賜上野動物園 公式園内マップ",
    )


def build_kasai_rinkai() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#edf4f9" stroke="{BLUE_EDGE}" stroke-width="1.2"/>

  <!-- 中央ガラスドーム -->
  <circle cx="480" cy="144" r="46" fill="#d9eefc" stroke="{BLUE_EDGE}" stroke-width="2.4"/>
  <circle cx="480" cy="144" r="32" fill="none" stroke="#85b5d8" stroke-width="1.2" stroke-dasharray="4,3"/>
  <text class="t-ui" x="480" y="140" text-anchor="middle" font-size="12.5" font-weight="700" fill="#17446f">ガラスドーム</text>
  <text class="t-ui" x="480" y="157" text-anchor="middle" font-size="10.2" fill="#2c5f8a">入口・導入空間</text>

  <!-- 世界の海 -->
  {box(52, 168, 260, 152, "世界の海", ["サンゴ礁の海", "極地の海・浮遊生物", "海藻の林など", "各地の海洋環境を再現"], BLUE, BLUE_EDGE, "#19436e", 15, 11.2, badge="屋内展示", badge_fill=BLUE_EDGE)}

  <!-- 大洋の航海者（ドーナツ型水槽モチーフ） -->
  <rect x="336" y="204" width="288" height="174" rx="12" fill="#153c63" stroke="{GOLD}" stroke-width="2"/>
  <circle cx="480" cy="285" r="65" fill="none" stroke="#6ec1e8" stroke-width="15"/>
  <circle cx="480" cy="285" r="56" fill="#153c63"/>
  <text class="t-ui" x="480" y="271" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">大洋の航海者</text>
  <text class="t-ui" x="480" y="290" text-anchor="middle" font-size="10.4" fill="#f3e09f">ドーナツ型大水槽</text>
  <text class="t-ui" x="480" y="307" text-anchor="middle" font-size="9.2" fill="#d9ebf7">水量2200立方メートル</text>
  <text class="t-ui" x="480" y="368" text-anchor="middle" font-size="10.4" fill="#e2eff8">クロマグロ回遊・アクアシアター</text>

  <!-- 東京の海 -->
  {box(648, 168, 260, 152, "東京の海", ["東京湾の内湾から", "伊豆諸島・小笠原諸島まで", "東京をとりまく豊かな海"], TEAL, TEAL_EDGE, "#1d564f", 15, 11.2, badge="身近な海", badge_fill=TEAL_EDGE)}

  <!-- 下段：ペンギン・水辺の自然・サービス -->
  {box(52, 394, 272, 72, "ペンギンの生態（屋外）", ["フンボルトペンギン等の展示", "水中・陸上の双方から観察"], WARM, WARM_EDGE, "#6c4213", 13.5, 10.6)}
  {box(344, 394, 272, 72, "水辺の自然（屋外）", ["淡水池・池沼と周辺の生き物"], GREEN, GREEN_EDGE, "#2c5520", 13.5, 10.6)}
  {box(636, 394, 272, 72, "売店・食事処・資料室", ["売店（アクアマリン）・食堂", "情報資料室ほか"], GOLD_LIGHT, GOLD, "#694a0e", 13, 10.6)}

  <!-- 矢印 -->
  <line x1="480" y1="190" x2="480" y2="206" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="312" y1="264" x2="336" y2="264" stroke="{NAVY_SOFT}" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="624" y1="264" x2="648" y2="264" stroke="{NAVY_SOFT}" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="200" y1="320" x2="188" y2="394" stroke="{NAVY_SOFT}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <line x1="760" y1="320" x2="772" y2="394" stroke="{NAVY_SOFT}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  '''
    return svg_shell(
        "葛西臨海水族園",
        "館内・屋外エリア 概念構成図",
        body,
        [
            ("#153c63", GOLD, "ドーナツ型大水槽"),
            (BLUE, BLUE_EDGE, "世界の海"),
            (TEAL, TEAL_EDGE, "東京の海"),
            (WARM, WARM_EDGE, "ペンギンの生態"),
            (GREEN, GREEN_EDGE, "水辺の自然"),
        ],
        "葛西臨海水族園 公式園内マップ",
    )


def build_rikugien() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#edf4e8" stroke="{GREEN_EDGE}" stroke-width="1.3"/>
  {compass(894, 120)}

  <!-- 園路（回遊ルート概念） -->
  <ellipse cx="475" cy="272" rx="348" ry="140" fill="none" stroke="#c8b99c" stroke-width="14" stroke-dasharray="2,0" opacity="0.55"/>

  <!-- 大泉水 -->
  <path d="M 248 278 C 245 202, 370 165, 495 178 C 625 190, 698 228, 690 292 C 682 346, 560 368, 442 356 C 325 344, 250 326, 248 278 Z" fill="{WATER}" stroke="{WATER_EDGE}" stroke-width="2.2"/>
  <text class="t-head" x="456" y="218" text-anchor="middle" font-size="16" fill="#1b4d75">大泉水</text>

  <!-- 中の島・蓬萊島 -->
  <ellipse cx="520" cy="284" rx="52" ry="30" fill="#d6e7cb" stroke="{GREEN_EDGE}" stroke-width="1.5"/>
  <text class="t-ui" x="520" y="288" text-anchor="middle" font-size="11.5" font-weight="700" fill="#29521f">中の島</text>
  <ellipse cx="364" cy="280" rx="36" ry="22" fill="#d6e7cb" stroke="{GREEN_EDGE}" stroke-width="1.5"/>
  <text class="t-ui" x="364" y="284" text-anchor="middle" font-size="11" font-weight="700" fill="#29521f">蓬萊島</text>

  <!-- 渡月橋 -->
  <rect x="646" y="242" width="46" height="14" rx="3" fill="#c9bfa8" stroke="#6d6453" stroke-width="1.2" transform="rotate(-18 669 249)"/>
  <text class="t-ui" x="698" y="252" font-size="11.4" font-weight="700" fill="#4f4535">渡月橋</text>

  <!-- 周辺見どころ -->
  {box(56, 102, 196, 54, "正門・サービスセンター", ["入園口・案内所（駒込駅側）"], GOLD_LIGHT, GOLD, "#694a0e", 12, 9.8, sw=1.8)}
  {box(280, 102, 174, 54, "内庭大門", ["しだれ桜の広場"], ROSE, ROSE_EDGE, "#6c2345", 12.6, 10)}
  {box(566, 106, 144, 50, "吹上浜・吹上茶屋", ["休憩・抹茶処"], WARM, WARM_EDGE, "#6c4213", 11.6, 9.6)}
  {box(748, 178, 146, 52, "藤代峠（園内最高）", ["標高35メートル"], GREEN, GREEN_EDGE, "#29521f", 11.4, 9.6)}
  {box(742, 314, 152, 52, "つつじ茶屋", ["紅葉・ツツジの名所"], WARM, WARM_EDGE, "#6c4213", 12, 9.6)}
  {box(510, 396, 174, 52, "滝見茶屋・心泉亭", ["せせらぎと林間の茶屋"], WARM, WARM_EDGE, "#6c4213", 11.8, 9.6)}
  {box(224, 396, 184, 52, "宜春亭（休憩所兼売店）", ["池を望む茶屋"], WARM, WARM_EDGE, "#6c4213", 11.6, 9.6)}
  {box(56, 250, 166, 62, "出汐湊", ["右手：中の島", "左手：蓬萊島を望む"], GOLD_LIGHT, GOLD, "#694a0e", 12.4, 9.8)}

  <!-- 矢印 -->
  <line x1="252" y1="129" x2="280" y2="129" stroke="{NAVY_SOFT}" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="222" y1="281" x2="248" y2="281" stroke="#9c7224" stroke-width="1.6" stroke-dasharray="3,2"/>
  <text class="t-ui" x="150" y="348" font-size="10.6" fill="{SUB}">※園内4箇所に土橋を配置</text>
  <text class="t-ui" x="150" y="366" font-size="10.6" fill="{SUB}">（千鳥・白鴎・山陰・藤浪）</text>
  '''
    return svg_shell(
        "六義園",
        "回遊式築山泉水庭園 概念図",
        body,
        [
            (WATER, WATER_EDGE, "大泉水（池）"),
            ("#d6e7cb", GREEN_EDGE, "築山・島"),
            (WARM, WARM_EDGE, "茶屋・休憩所"),
            (GOLD_LIGHT, GOLD, "正門・眺望点"),
            (ROSE, ROSE_EDGE, "しだれ桜広場"),
        ],
        "六義園 公式庭園マップ",
    )


def build_shinjuku_gyoen() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#e9f3e4" stroke="{GREEN_EDGE}" stroke-width="1.3"/>
  {compass(896, 120)}

  <!-- 西・北西：母と子の森・新宿門 -->
  {box(52, 108, 174, 104, "母と子の森", ["武蔵野の里山を模した", "自然観察エリア"], "#d7ebd0", GREEN_EDGE, "#264e1c", 13.5, 10.4)}
  {box(52, 232, 152, 56, "新宿門", ["主な入園門"], GOLD_LIGHT, GOLD, "#694a0e", 13, 10, sw=2)}
  {box(52, 310, 174, 62, "案内所・展示室", ["案内所・美術展示室"], SLATE, SLATE_EDGE, NAVY, 12, 10)}

  <!-- 中央：風景式庭園 -->
  <ellipse cx="436" cy="236" rx="176" ry="118" fill="#dcefd3" stroke="{GREEN_EDGE}" stroke-width="1.8"/>
  <text class="t-head" x="436" y="218" text-anchor="middle" font-size="16" fill="#28521e">イギリス風景式庭園</text>
  <text class="t-ui" x="436" y="242" text-anchor="middle" font-size="11.2" fill="#3a6330">広大な芝生と巨樹の景観</text>
  {box(348, 268, 176, 46, "旧洋館御休所", ["歴史的建造物"], WARM, WARM_EDGE, "#6c4213", 12, 9.8)}

  <!-- 南：日本庭園 -->
  <path d="M 190 368 Q 350 344, 520 374 Q 560 400, 528 430 Q 380 456, 200 426 Q 160 400, 190 368 Z" fill="{WATER}" stroke="{WATER_EDGE}" stroke-width="1.8"/>
  <text class="t-ui" x="360" y="394" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1c4f78">日本庭園（上の池・中の池・下の池）</text>
  <text class="t-ui" x="360" y="414" text-anchor="middle" font-size="10.8" fill="#2a5d85">旧御凉亭・茶室（楽羽亭）</text>

  <!-- 千駄ヶ谷門 -->
  {box(286, 434, 148, 38, "千駄ヶ谷門", ["南側入園門"], GOLD_LIGHT, GOLD, "#694a0e", 11.8, 9.5, sw=1.8)}

  <!-- 東：整形式庭園 -->
  {box(646, 190, 214, 160, "フランス式整形庭園", ["バラ花壇・プラタナス並木", "左右対称の整然とした構成"], ROSE, ROSE_EDGE, "#6c2345", 13.5, 10.6)}

  <!-- 北東：玉藻池・大温室・大木戸門 -->
  {box(560, 104, 150, 62, "玉藻池", ["江戸期の庭園遺構"], WATER, WATER_EDGE, "#1d4f78", 12.6, 10)}
  {box(728, 104, 132, 62, "大温室", ["熱帯低地の植物等"], TEAL, TEAL_EDGE, "#1e564e", 12.6, 10)}
  {box(728, 372, 166, 58, "大木戸門", ["※2026年12月工事", "通行規制案内あり"], GOLD_LIGHT, GOLD, "#694a0e", 12.2, 9.5, sw=1.8, dash="4,3")}

  {note_strip(52, 444, 216, 28, "3つの門から各庭園へ回遊可")}
  '''
    return svg_shell(
        "新宿御苑",
        "園内3様式庭園・施設 概念配置図",
        body,
        [
            ("#dcefd3", GREEN_EDGE, "風景式庭園・里山"),
            (ROSE, ROSE_EDGE, "整形式庭園（バラ）"),
            (WATER, WATER_EDGE, "日本庭園・玉藻池"),
            (TEAL, TEAL_EDGE, "大温室"),
            (GOLD_LIGHT, GOLD, "入園門（3箇所）"),
        ],
        "環境省・国民公園協会 新宿御苑マップ",
    )


def build_suntory_musashino() -> str:
    steps = [
        ("1", "受付・集合", ["事前予約制", "シャトルバスまたは徒歩"], GOLD_LIGHT, GOLD, "#694a0e"),
        ("2", "こだわり紹介", ["1963年開設の歴史", "天然水・素材・哲学"], BLUE, BLUE_EDGE, "#18436d"),
        ("3", "製造工程見学", ["案内係によるツアー", "仕込・発酵等の工程紹介"], TEAL, TEAL_EDGE, "#1e564e"),
        ("4", "試飲体験", ["注ぎたてのビール提供", "20歳未満は飲料変更"], WARM, WARM_EDGE, "#6c4213"),
        ("5", "ショップ", ["営業時間 11:00〜16:50", "限定のおつまみ・土産"], ROSE, ROSE_EDGE, "#6c2345"),
    ]
    parts = [
        f'<rect x="28" y="84" width="904" height="398" rx="12" fill="#fbf9f4" stroke="{PAPER_EDGE}" stroke-width="1.2"/>',
        f'<text class="t-ui" x="480" y="122" text-anchor="middle" font-size="14.5" font-weight="700" fill="{NAVY}">見学ツアーの基本フロー（案内係同行・事前予約制）</text>',
        f'<text class="t-ui" x="480" y="144" text-anchor="middle" font-size="11.2" fill="{SUB}">※工場内部の詳細な部屋配置は非公開のため、公式案内に基づく見学の流れを概念図で示しています</text>',
    ]
    sx = 46
    for i, (num, title, lines, fill, stroke, tc) in enumerate(steps):
        parts.append(f'<rect x="{sx}" y="182" width="154" height="162" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{sx + 77}" cy="212" r="18" fill="{NAVY}"/>')
        parts.append(f'<text class="t-ui" x="{sx + 77}" y="217.5" text-anchor="middle" font-size="14" font-weight="700" fill="#f3e09f">{num}</text>')
        parts.append(f'<text class="t-ui" x="{sx + 77}" y="256" text-anchor="middle" font-size="14" font-weight="700" fill="{tc}">{esc(title)}</text>')
        ly = 282
        for ln in lines:
            parts.append(f'<text class="t-ui" x="{sx + 77}" y="{ly}" text-anchor="middle" font-size="10.8" fill="{SUB}">{esc(ln)}</text>')
            ly += 18
        if i < len(steps) - 1:
            ax1 = sx + 154
            ax2 = sx + 178
            parts.append(f'<line x1="{ax1}" y1="262" x2="{ax2 - 2}" y2="262" stroke="{NAVY_SOFT}" stroke-width="2.4" marker-end="url(#arrow)"/>')
        sx += 178

    parts.append(box(46, 376, 420, 74, "アクセス（分倍河原駅・府中本町駅）", ["無料シャトルバス運行（競馬開催日等は注意）", "住所：東京都府中市矢崎町3-1"], SLATE, SLATE_EDGE, NAVY, 12.6, 10.6))
    parts.append(box(494, 376, 420, 74, "予約・参加条件", ["複数コース（有料・事前決済含む）を公式案内で受付", "飲酒運転防止・20歳未満の飲酒禁止を遵守"], GOLD_LIGHT, GOLD, "#694a0e", 12.6, 10.6))
    return svg_shell(
        "サントリー〈天然水のビール工場〉東京・武蔵野",
        "見学ツアー 動線概念図",
        "\n  ".join(parts),
        [
            (GOLD_LIGHT, GOLD, "受付・条件案内"),
            (BLUE, BLUE_EDGE, "素材・歴史紹介"),
            (TEAL, TEAL_EDGE, "製造工程見学"),
            (WARM, WARM_EDGE, "試飲体験"),
            (ROSE, ROSE_EDGE, "ショップ"),
        ],
        "サントリー 東京・武蔵野 公式案内",
    )


def build_fire_museum() -> str:
    floors = [
        ("10階", "防災ラウンジ", "食事可・新宿副都心や富士山の眺望", GREEN, GREEN_EDGE, ""),
        ("7階", "図書資料室", "消防関係の資料閲覧（水・金・日午後／事前予約制）", SLATE, SLATE_EDGE, ""),
        ("6階", "企画展示室", "特別展の開催・消防に関する映画上映", ROSE, ROSE_EDGE, ""),
        ("5階", "消防の夜明け", "江戸時代の火消・ジオラマ／屋外ヘリコプター展示", WARM, WARM_EDGE, ""),
        ("4階", "消防の変遷", "明治〜昭和初期の消防の歴史と装備", BLUE, BLUE_EDGE, ""),
        ("3階", "現代の消防", "現在の消防活動・防災（※実演舞台は休止中案内あり）", TEAL, TEAL_EDGE, ""),
        ("1階", "入口・総合案内", "消防ヘリコプター展示・ミニ映像室", GOLD_LIGHT, GOLD, ""),
        ("地下1階", "消防自動車の変遷", "大正〜平成の車両7台・売店", WARM, WARM_EDGE, ""),
    ]
    parts = [
        f'<rect x="28" y="84" width="904" height="398" rx="12" fill="#f7f5f0" stroke="{PAPER_EDGE}" stroke-width="1.2"/>',
        f'<text class="t-ui" x="150" y="112" text-anchor="middle" font-size="13.5" font-weight="700" fill="{NAVY}">階数（縦断面構成）</text>',
        f'<text class="t-ui" x="540" y="112" text-anchor="middle" font-size="13.5" font-weight="700" fill="{NAVY}">主な展示・施設内容</text>',
    ]
    fy = 124
    for fl, title, desc, fill, stroke, dash in floors:
        parts.append(f'<rect x="46" y="{fy}" width="92" height="38" rx="6" fill="{NAVY}"/>')
        parts.append(f'<text class="t-ui" x="92" y="{fy + 24}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#f3e09f">{fl}</text>')
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'<rect x="148" y="{fy}" width="218" height="38" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash_attr}/>')
        parts.append(f'<text class="t-ui" x="257" y="{fy + 24}" text-anchor="middle" font-size="13" font-weight="700" fill="{TEXT}">{esc(title)}</text>')
        parts.append(f'<rect x="374" y="{fy}" width="538" height="38" rx="6" fill="#ffffff" stroke="{PAPER_EDGE}" stroke-width="1.2"/>')
        parts.append(f'<text class="t-ui" x="390" y="{fy + 24}" font-size="12" fill="{SUB}">{esc(desc)}</text>')
        fy += 44

    # 昇降機帯の注記（概念表示）
    parts.append(f'<text class="t-ui" x="912" y="486" text-anchor="end" font-size="10.4" fill="{SUB}">※2階・8階・9階は一般展示対象外のため省略しています</text>')
    return svg_shell(
        "消防博物館（東京消防庁消防防災資料センター）",
        "地下1階〜10階 階別断面図",
        "\n  ".join(parts),
        [
            (WARM, WARM_EDGE, "江戸・車両展示"),
            (BLUE, BLUE_EDGE, "明治〜昭和史"),
            (TEAL, TEAL_EDGE, "現代の消防"),
            (ROSE, ROSE_EDGE, "企画展示"),
            (GREEN, GREEN_EDGE, "展望休憩所"),
        ],
        "東京消防庁 消防博物館 公式案内",
    )


def build_tokyo_metro_museum() -> str:
    body = f'''
  <rect x="28" y="84" width="904" height="398" rx="12" fill="#f0f4f8" stroke="{BLUE_EDGE}" stroke-width="1.2"/>

  <!-- 展示コーナー群（公式案内の6主題＋体験・付帯施設） -->
  {box(48, 106, 274, 110, "地下鉄の歴史", ["日本初の地下鉄開通〜現在", "車両1001号車（重要文化財）", "丸ノ内線301号車"], WARM, WARM_EDGE, "#6c4213", 14, 10.6, badge="実物車両", badge_fill="#9c6b2d")}
  {box(342, 106, 276, 110, "地下鉄をつくる", ["トンネル建設技術を紹介", "掘削機の先端円盤", "地下工事の立体映像室"], BLUE, BLUE_EDGE, "#19436e", 14, 10.6, badge="建設技術", badge_fill=BLUE_EDGE)}
  {box(638, 106, 274, 110, "地下鉄をまもる", ["安全運行のための仕組み", "総合指令所体験コーナー", "単線トンネルの実物展示"], TEAL, TEAL_EDGE, "#1e564e", 14, 10.6, badge="安全管理", badge_fill=TEAL_EDGE)}

  {box(48, 238, 274, 110, "旅客サービス", ["分かりやすい案内表示", "駅を快適に使う工夫"], SLATE, SLATE_EDGE, "#344459", 14, 10.6)}
  {box(342, 238, 276, 110, "地下鉄車両のしくみ", ["東京高速鉄道129号車", "走る仕組み・制動装置の解説"], WARM, WARM_EDGE, "#6c4213", 14, 10.6)}
  {box(638, 238, 274, 110, "日本と世界の地下鉄", ["国内各都市および", "世界の地下鉄網を紹介"], BLUE, BLUE_EDGE, "#19436e", 14, 10.6)}

  <!-- 体験・付帯設備 -->
  {box(48, 370, 398, 92, "体験コーナー（運転模擬装置・模型・クイズ）", ["銀座線・東西線等の運転模擬体験（16時40分終了）", "地下走行の立体模型運行（1日4回）／3段階クイズ"], ROSE, ROSE_EDGE, "#6c2345", 13.5, 10.6, badge="体験・学習", badge_fill=ROSE_EDGE)}
  {box(466, 370, 212, 92, "ホール（映像上映）", ["平日・土日で異なる", "アニメ・建設映画を上映"], GREEN, GREEN_EDGE, "#2c5520", 13.2, 10.4)}
  {box(698, 370, 214, 92, "売店・休憩・授乳室", ["オリジナル雑貨・書籍", "※休憩所は飲食不可"], GOLD_LIGHT, GOLD, "#694a0e", 13, 10.4)}

  <line x1="322" y1="160" x2="342" y2="160" stroke="{NAVY_SOFT}" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="618" y1="160" x2="638" y2="160" stroke="{NAVY_SOFT}" stroke-width="1.8" marker-end="url(#arrow)"/>
  '''
    return svg_shell(
        "地下鉄博物館",
        "館内展示コーナー 概念構成図",
        body,
        [
            (WARM, WARM_EDGE, "実物車両・仕組み"),
            (BLUE, BLUE_EDGE, "建設・世界の地下鉄"),
            (TEAL, TEAL_EDGE, "安全・指令体験"),
            (ROSE, ROSE_EDGE, "運転体験・模型"),
            (GREEN, GREEN_EDGE, "上映ホール"),
        ],
        "地下鉄博物館 公式館内案内",
    )


DIAGRAMS = [
    {
        "id": "tokyo-national-museum",
        "title": "構内建物 概念配置図",
        "caption": "正門プラザから本館・平成館・東洋館・法隆寺宝物館・黒田記念館・北側庭園への大まかな位置関係。",
        "builder": build_tokyo_national_museum,
        "official_map_url": "https://www.tnm.jp/modules/r_free_page/index.php?id=114",
        "summary": "広大な構内に本館（日本ギャラリー）・平成館（考古・特別展）・東洋館（アジアギャラリー）・法隆寺宝物館・表慶館・黒田記念館が並ぶ構成です。",
        "zones": [
            {"name": "正門プラザ", "detail": "チケット売場・総合案内・授乳室"},
            {"name": "本館（日本ギャラリー）", "detail": "2階「日本美術の流れ」・1階ジャンル別展示"},
            {"name": "平成館", "detail": "1階考古展示室・2階特別展専用"},
            {"name": "東洋館（アジアギャラリー）", "detail": "中国・朝鮮・東南アジア・インド・西域の美術、別棟飲食施設"},
            {"name": "法隆寺宝物館", "detail": "法隆寺献納宝物・1階レストラン"},
            {"name": "表慶館（重文）", "detail": "展示環境整備のため通常休館（催し物開催時のみ開館）"},
            {"name": "黒田記念館", "detail": "黒田清輝作品・別館カフェ"},
            {"name": "北側庭園・茶室・屋外展示", "detail": "茶室5棟・黒門・校倉など"},
        ],
        "notes": "工事や特別展により通行・公開状況が変わる場合があります。最新の開館棟は公式サイトでご確認ください。",
        "source_urls": [
            "https://www.tnm.jp/modules/r_free_page/index.php?id=114",
            "https://www.tnm.jp/modules/r_free_page/index.php?id=115",
            "https://www.tnm.jp/modules/r_free_page/index.php?id=116",
            "https://www.tnm.jp/modules/r_free_page/index.php?id=118",
        ],
        "search_keywords": ["構成図", "配置図", "本館", "平成館", "東洋館", "法隆寺宝物館", "表慶館", "黒田記念館"],
    },
    {
        "id": "edo-tokyo-open-air-architectural-museum",
        "title": "園内3ゾーン 復元建造物配置図",
        "caption": "ビジターセンターのあるセンターゾーンを中心に、西ゾーン（住宅・茅葺き民家）と東ゾーン（下町中通り・商店）が広がる構成。",
        "builder": build_edo_tokyo_open_air,
        "official_map_url": "https://www.tatemonoen.jp/pdf/web_map.pdf",
        "summary": "小金井公園内にある野外博物館で、センター・西・東の3ゾーンに分かれて江戸〜昭和の歴史的建造物を復元・展示しています。",
        "zones": [
            {"name": "センターゾーン", "detail": "ビジターセンター（旧光華殿）・旧自証院霊屋・高橋是清邸・会水庵"},
            {"name": "西ゾーン", "detail": "常盤台写真場・三井八郎右衞門邸・前川國男邸・田園調布の家（大川邸）・小出邸・デ・ラランデ邸・吉野家・綱島家・奄美の高倉・八王子千人同心組頭の家"},
            {"name": "東ゾーン", "detail": "子宝湯・万徳旅館・丸二商店・植村邸・万世橋交番・天明家・下町中通り"},
        ],
        "notes": "建物の内部公開範囲や保存修理状況は時期により異なります。",
        "source_urls": [
            "https://www.tatemonoen.jp/pdf/web_map.pdf",
            "https://www.tatemonoen.jp/restore/intro/center.php",
            "https://www.tatemonoen.jp/restore/intro/west.php",
            "https://www.tatemonoen.jp/restore/intro/east.php",
        ],
        "search_keywords": ["配置図", "センターゾーン", "西ゾーン", "東ゾーン", "子宝湯", "デ・ラランデ邸", "前川國男邸"],
    },
    {
        "id": "teien-art-museum",
        "title": "本館各階・新館・庭園 部屋割り図",
        "caption": "旧朝香宮邸（本館）1〜3階の各部屋構成と、連絡通路で結ばれる新館ギャラリーおよび庭園の位置関係。",
        "builder": build_teien_art_museum,
        "official_map_url": "https://www.teien-art-museum.ne.jp/museum/floor_map/",
        "summary": "アール・デコ様式の本館（1階公的空間・2階私的空間・3階温室）と、現代的な展示室を備えた新館、3つの趣を持つ庭園からなる美術館です。",
        "zones": [
            {"name": "本館1階", "detail": "玄関・受付・第一応接室・大広間・次室・小客室・大客室・大食堂・喫煙室・小食堂・ロッカー室・救護室・授乳室"},
            {"name": "本館2階", "detail": "第一階段・二階広間・若宮居間/寝室・合の間・書斎・書庫・殿下居間/寝室・第一浴室・妃殿下寝室/居間・ベランダ・北の間・姫宮寝室/居間・第二階段"},
            {"name": "本館3階", "detail": "ウインターガーデン（温室）"},
            {"name": "新館", "detail": "ギャラリー1・ギャラリー2・ロビー・ミュージアムショップ・カフェ"},
            {"name": "庭園・敷地", "detail": "芝庭・日本庭園・西洋庭園・チケット売場・レストラン"},
        ],
        "notes": "2026年12月時点で庭園の大規模改修（2027年3月末まで予定）およびレストラン休業予定が案内されています。最新の公開範囲は公式サイトでご確認ください。",
        "source_urls": [
            "https://www.teien-art-museum.ne.jp/museum/floor_map/",
        ],
        "search_keywords": ["部屋割り", "間取り", "旧朝香宮邸", "大客室", "大食堂", "ウインターガーデン", "新館ギャラリー"],
    },
    {
        "id": "nmwa",
        "title": "本館・新館・企画展示館 構成図",
        "caption": "世界文化遺産の本館を中心に、前庭の屋外彫刻、東側の新館、西側・前庭地下の企画展示館が連絡する構造。",
        "builder": build_nmwa,
        "official_map_url": "https://www.nmwa.go.jp/jp/visit/floorplans.html",
        "summary": "ル・コルビュジエ設計の本館と、松方コレクションや近現代美術を展示する新館、大規模特別展用の企画展示館が一体化した構成です。",
        "zones": [
            {"name": "前庭（屋外彫刻）", "detail": "ロダンの彫刻作品群などを展示する無料エリア"},
            {"name": "自由利用エリア", "detail": "本館ロビー・19世紀ホール・カフェすいれん・ミュージアムショップ"},
            {"name": "本館", "detail": "1959年竣工・世界文化遺産。14〜18世紀の絵画など常設展示"},
            {"name": "新館", "detail": "1979年増築。松方コレクションと19〜20世紀美術、版画・素描・小企画展示室"},
            {"name": "企画展示館", "detail": "前庭地下の企画展示室と本館西側の地上棟"},
        ],
        "notes": "展示替えや特別展開催時は導線・閉鎖室が変わる場合があります。",
        "source_urls": [
            "https://www.nmwa.go.jp/jp/visit/floorplans.html",
            "https://www.nmwa.go.jp/jp/about/building.html",
        ],
        "search_keywords": ["構成図", "フロアプラン", "本館", "新館", "企画展示館", "ル・コルビュジエ", "19世紀ホール"],
    },
    {
        "id": "national-museum-of-nature-and-science",
        "title": "日本館・地球館 階別構成図",
        "caption": "日本館（地下1階〜3階・北翼/南翼）と地球館（地下3階〜屋上）の階層ごとのテーマ一覧。",
        "builder": build_kahaku,
        "official_map_url": "https://www.kahaku.go.jp/riyou/kannai-guide/floormap.html",
        "summary": "日本の自然と列島を扱う「日本館」と、地球史・生命進化・科学技術を扱う全8層の「地球館」の2棟が連絡通路で結ばれています。",
        "zones": [
            {"name": "日本館 3階", "detail": "北翼：日本列島の生い立ち／南翼：日本列島の素顔"},
            {"name": "日本館 2階", "detail": "北翼：日本人と自然／南翼：生き物たちの日本列島"},
            {"name": "日本館 1階", "detail": "北翼：企画展示室／中央ホール／南翼：自然を見る技"},
            {"name": "日本館 地下1階", "detail": "北翼：シアター36○／中央：フーコーの振り子／南翼：ミュージアムショップ"},
            {"name": "地球館 屋上・3階", "detail": "屋上：ハーブガーデンスカイデッキ／3階：親と子のたんけんひろばコンパス・大地を駆ける生命"},
            {"name": "地球館 2階・中2階", "detail": "2階：科学技術で地球を探る・科学と技術の歩み（一部改修中）／中2階：科学技術の偉人たち"},
            {"name": "地球館 1階", "detail": "地球史ナビゲーター・地球の多様な生き物たち"},
            {"name": "地球館 地下1〜3階", "detail": "地下1階：恐竜の謎・特別展示室／地下2階：誕生と絶滅・人類の進化／地下3階：自然のしくみ（2026年9月8日〜展示改修閉鎖中）"},
        ],
        "notes": "地球館地下3階および2階の一部は改修閉鎖中（2026年12月確認）。訪問前に公式フロアマップをご確認ください。",
        "source_urls": [
            "https://www.kahaku.go.jp/riyou/kannai-guide/floormap.html",
        ],
        "search_keywords": ["階別", "フロアマップ", "日本館", "地球館", "シアター", "恐竜", "コンパス"],
    },
    {
        "id": "tamarokuto-science-center",
        "title": "5つの展示室・ドーム 概念構成図",
        "caption": "大型プラネタリウムドームと5つの体験型展示室、ボイジャー実物大模型の吹抜けを中心とした構成。",
        "builder": build_tamarokuto,
        "official_map_url": "https://www.tamarokuto.or.jp/",
        "summary": "「チャレンジ・からだ・しくみ・自然・地球」の5展示室と大型プラネタリウムドーム「サイエンスエッグ」を備える体験型科学館です。",
        "zones": [
            {"name": "展示室1〜5", "detail": "チャレンジの部屋・からだの部屋・しくみの部屋・自然の部屋・地球の部屋"},
            {"name": "サイエンスエッグ", "detail": "プラネタリウムドーム（2階入口・定員220人）"},
            {"name": "吹抜け・ボイジャー実物大模型", "detail": "地下1階から見上げ、2階ホワイエから水平観察"},
            {"name": "主な階別設備", "detail": "地下1階：エントランス・イベントホール／2階：科学学習室・図書・カフェ／3階：車いす観覧スペース／館庭"},
        ],
        "notes": "公式フロア案内ページは自動取得不可のため、公式記事で確認できた展示室名・設備を概念図に整理しています。各展示室の正確な階配置は現地案内・公式サイトでご確認ください。",
        "source_urls": [
            "https://www.tamarokuto.or.jp/",
        ],
        "search_keywords": ["構成図", "サイエンスエッグ", "チャレンジの部屋", "からだの部屋", "しくみの部屋", "自然の部屋", "地球の部屋"],
    },
    {
        "id": "ueno-zoo",
        "title": "東園・西園 園内エリア配置図",
        "caption": "表門のある東園と不忍池北側の西園が、いそっぷ橋および園内シャトルバスで結ばれている構成。",
        "builder": build_ueno_zoo,
        "official_map_url": "https://www.tokyo-zoo.net/ueno/map/index.html",
        "summary": "東園（ゾウ・ゴリラ・トラ・クマ・ホッキョクグマ等）と西園（パンダのもり・キリン・カバ・小獣館・子ども動物園すてっぷ等）の2エリア構成です。",
        "zones": [
            {"name": "東園", "detail": "表門・ゾウのすむ森・ゴリラ・トラのすむ森・クマたちの丘・ホッキョクグマとアザラシの海・日本の動物・夜の森・バク・歴史的建造物"},
            {"name": "園内連絡", "detail": "いそっぷ橋（徒歩）＋園内シャトルバス（東園動物医療センター前〜西園いそっぷ橋下、約300m）"},
            {"name": "西園", "detail": "弁天門・池之端門・パンダのもり・キリン/カバ/サイ/ハシビロコウ・アイアイのすむ森・小獣館・両生爬虫類館・子ども動物園すてっぷ"},
        ],
        "notes": "展示動物の公開状況やシャトルバス運行時間は変更になる場合があります。公式サイトの最新マップをご確認ください。",
        "source_urls": [
            "https://www.tokyo-zoo.net/ueno/map/index.html",
            "https://www.tokyo-zoo.net/ueno/exhibits/index.html",
            "https://www.tokyo-zoo.net/ueno/visitor-info/shuttle/index.html",
        ],
        "search_keywords": ["園内マップ", "東園", "西園", "いそっぷ橋", "パンダのもり", "子ども動物園すてっぷ"],
    },
    {
        "id": "kasai-rinkai-aquarium",
        "title": "館内・屋外エリア 概念構成図",
        "caption": "象徴的なガラスドームの入口から、ドーナツ型大水槽「大洋の航海者」・世界の海・東京の海・屋外エリアへつながる構成。",
        "builder": build_kasai_rinkai,
        "official_map_url": "https://www.tokyo-zoo.net/kasai/map/index.html",
        "summary": "水量2,200立方メートルのドーナツ型大水槽を核に、世界各地の海・東京の海・ペンギン・水辺の自然を巡る水族園です。",
        "zones": [
            {"name": "ガラスドーム", "detail": "入口・エントランス"},
            {"name": "大洋の航海者", "detail": "水量2,200立方メートルのドーナツ型大水槽・クロマグロ回遊・アクアシアター"},
            {"name": "世界の海", "detail": "サンゴ礁の海・極地の海・浮遊生物・海藻の林"},
            {"name": "東京の海", "detail": "東京湾〜伊豆・小笠原諸島の海洋生物"},
            {"name": "ペンギンの生態（屋外）", "detail": "フンボルトペンギン等の展示・水中観察"},
            {"name": "水辺の自然・サービス", "detail": "屋外の池沼エリア・ギフトショップ「アクアマリン」・レストラン・情報資料室"},
        ],
        "notes": "生物展示や工事区画は時期により入れ替わります。",
        "source_urls": [
            "https://www.tokyo-zoo.net/kasai/map/index.html",
            "https://www.tokyo-zoo.net/kasai/exhibits/index.html",
            "https://www.tokyo-zoo.net/kasai/about/index.html",
        ],
        "search_keywords": ["園内マップ", "ガラスドーム", "大洋の航海者", "ドーナツ型大水槽", "世界の海", "東京の海", "ペンギンの生態"],
    },
    {
        "id": "rikugien",
        "title": "回遊式築山泉水庭園 概念図",
        "caption": "大泉水を中心に、中の島・蓬萊島・出汐湊・渡月橋・藤代峠・各茶屋を結ぶ回遊園路のイメージ。",
        "builder": build_rikugien,
        "official_map_url": "https://www.tokyo-park.or.jp/park/rikugien/index.html",
        "summary": "和歌の情景を取り入れた回遊式築山泉水庭園で、中央の大泉水と築山・茶屋・橋をめぐりながら四季の風景を楽しめます。",
        "zones": [
            {"name": "正門・内庭大門", "detail": "正門・サービスセンターからしだれ桜のある内庭大門へ"},
            {"name": "大泉水と島", "detail": "中の島・蓬萊島・出汐湊（右手中の島・左手蓬萊島を望む）"},
            {"name": "橋と峠", "detail": "渡月橋（2枚の大岩の石橋）・土橋4箇所（千鳥・白鴎・山陰・藤浪）・藤代峠（標高35m）"},
            {"name": "茶屋・休憩所", "detail": "吹上茶屋・つつじ茶屋・滝見茶屋・心泉亭・宜春亭"},
        ],
        "notes": "園路の高低差や混雑時の通行制限（紅葉・桜期）は公式サイトでご確認ください。",
        "source_urls": [
            "https://www.tokyo-park.or.jp/park/rikugien/index.html",
            "https://www.tokyo-park.or.jp/park/rikugien/assets/files/rikugi_map.pdf?date=20241214180908",
        ],
        "search_keywords": ["庭園マップ", "大泉水", "中の島", "蓬萊島", "出汐湊", "渡月橋", "藤代峠", "吹上茶屋"],
    },
    {
        "id": "shinjuku-gyoen",
        "title": "園内3様式庭園・施設 概念配置図",
        "caption": "風景式庭園・整形式庭園・日本庭園の3様式と、母と子の森・玉藻池・大温室・3つの入園門の位置関係。",
        "builder": build_shinjuku_gyoen,
        "official_map_url": "https://policies.env.go.jp/national-garden/shinjukugyoen/guide/map/",
        "summary": "3つの門（新宿門・大木戸門・千駄ヶ谷門）から、趣の異なる3様式庭園や大温室・自然観察エリアを巡れます。",
        "zones": [
            {"name": "イギリス風景式庭園", "detail": "広大な芝生と巨樹・旧洋館御休所"},
            {"name": "フランス式整形庭園", "detail": "バラ花壇・プラタナス並木"},
            {"name": "日本庭園", "detail": "上の池・中の池・下の池・旧御凉亭・茶室「楽羽亭」"},
            {"name": "自然・温室・遺構", "detail": "母と子の森・大温室・玉藻池・インフォメーションセンター"},
            {"name": "入園門", "detail": "新宿門・大木戸門・千駄ヶ谷門"},
        ],
        "notes": "2026年12月時点で大木戸門周辺の工事に伴う通行規制案内があります。最新の開園情報は公式サイトをご確認ください。",
        "source_urls": [
            "https://policies.env.go.jp/national-garden/shinjukugyoen/guide/map/",
            "https://fng.or.jp/shinjuku/access/map/",
        ],
        "search_keywords": ["園内マップ", "風景式庭園", "整形式庭園", "日本庭園", "母と子の森", "大温室", "玉藻池"],
    },
    {
        "id": "suntory-musashino-brewery",
        "title": "見学ツアー 動線概念図",
        "caption": "受付・こだわり紹介・案内係同行の製造工程見学・試飲体験・ショップまでの一連の流れ。",
        "builder": build_suntory_musashino,
        "official_map_url": "https://www.suntory.co.jp/factory/musashino/",
        "summary": "1963年開設のビール工場で、事前予約制のガイドツアーを通じて製造工程の見学と試飲・ショップ利用ができます。",
        "zones": [
            {"name": "1. 受付・集合", "detail": "事前予約確認（分倍河原駅シャトルバスまたは徒歩）"},
            {"name": "2. こだわり紹介", "detail": "1963年開設の歩み・天然水と素材へのこだわり"},
            {"name": "3. 製造工程見学", "detail": "案内係同行のツアーで製造工程をめぐる"},
            {"name": "4. 試飲体験", "detail": "注ぎたてのビール（20歳未満はソフトドリンク）"},
            {"name": "5. ショップ", "detail": "11:00〜16:50、限定のおつまみや土産"},
        ],
        "notes": "工場内部の具体的な部屋配置は非公開のため、公開されている見学フローのみを図示しています。コースや開催日時は公式サイトでご確認ください。",
        "source_urls": [
            "https://www.suntory.co.jp/factory/musashino/",
            "https://www.suntory.co.jp/factory/musashino/access/",
        ],
        "search_keywords": ["見学動線", "製造工程", "試飲", "ショップ", "シャトルバス"],
    },
    {
        "id": "fire-museum-tokyo",
        "title": "地下1階〜10階 階別断面図",
        "caption": "地下1階の車両展示から江戸の火消、明治〜現代の消防、企画展示室、図書資料室、10階展望ラウンジまでの縦構成。",
        "builder": build_fire_museum,
        "official_map_url": "https://www.tfd.metro.tokyo.lg.jp/taiken/hkkan/index.html",
        "summary": "江戸時代から現代までの消防の歴史と防災を、階層ごとの時代・テーマ展示で学べる無料ミュージアムです。",
        "zones": [
            {"name": "10階 防災ラウンジ", "detail": "食事可・新宿副都心や富士山の眺望"},
            {"name": "7階 図書資料室", "detail": "消防資料の閲覧（水・金・日午後・事前予約制）"},
            {"name": "6階 企画展示室", "detail": "特別展・映画上映"},
            {"name": "5階 消防の夜明け", "detail": "江戸時代の火消・ジオラマ・屋外消防ヘリコプター"},
            {"name": "4階 消防の変遷", "detail": "明治〜昭和初期の消防"},
            {"name": "3階 現代の消防", "detail": "現代の消防活動（ショーステージ休止案内あり）"},
            {"name": "1階 エントランス", "detail": "消防ヘリコプター展示・ミニシアター"},
            {"name": "地下1階", "detail": "大正〜平成の消防自動車7台・ミュージアムショップ"},
        ],
        "notes": "2階・8階・9階は一般展示対象外のため図内では省略しています。最新の実演・開室状況は公式サイトをご確認ください。",
        "source_urls": [
            "https://www.tfd.metro.tokyo.lg.jp/taiken/hkkan/index.html",
        ],
        "search_keywords": ["階別", "断面図", "防災ラウンジ", "消防自動車", "火消", "ヘリコプター"],
    },
    {
        "id": "tokyo-metro-museum",
        "title": "館内展示コーナー 概念構成図",
        "caption": "6つの展示主題コーナーと、運転シミュレーター・メトロパノラマ・ホール・売店等の構成。",
        "builder": build_tokyo_metro_museum,
        "official_map_url": "https://www.chikahaku.jp/facilities/",
        "summary": "葛西駅高架下にあり、「見て・触れて・動かして」地下鉄の歴史・建設・安全・車両の仕組みを学べる博物館です。",
        "zones": [
            {"name": "地下鉄の歴史", "detail": "1001号車（国の重要文化財指定）・丸ノ内線301号車"},
            {"name": "地下鉄をつくる", "detail": "シールドマシンカッターディスク・アンダーグラウンド3Dシアター"},
            {"name": "地下鉄をまもる", "detail": "総合指令所体験スペース・単線シールドトンネル"},
            {"name": "旅客サービス／車両のしくみ", "detail": "サインシステム・東京高速鉄道129号車"},
            {"name": "日本と世界の地下鉄", "detail": "国内外の地下鉄ネットワーク紹介"},
            {"name": "体験コーナー・付帯設備", "detail": "電車運転シミュレーター（16:40終了）・メトロパノラマ（1日4回）・地下鉄Q&A・ホール・売店・休憩コーナー（飲食不可）"},
        ],
        "notes": "展示コーナーは公式案内ページの一覧に基づき整理しています。実際の通路位置は現地案内をご確認ください。",
        "source_urls": [
            "https://www.chikahaku.jp/facilities/",
        ],
        "search_keywords": ["構成図", "1001号車", "301号車", "129号車", "運転シミュレーター", "メトロパノラマ"],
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
    registry = {}
    for spec in DIAGRAMS:
        fid = spec["id"]
        svg_text = spec["builder"]()
        validate_svg_no_ascii_letters(svg_text, fid)

        out_dir = DIAG_DIR / fid
        out_dir.mkdir(parents=True, exist_ok=True)
        out_svg = out_dir / "layout.svg"
        out_svg.write_text(svg_text, encoding="utf-8")

        rel_src = f"assets/diagrams/tokyo/{fid}/layout.svg"
        registry[fid] = {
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

    REG_PATH.parent.mkdir(parents=True, exist_ok=True)
    REG_PATH.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"レジストリ出力OK: {REG_PATH} ({len(registry)}施設)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
