#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
写真1枚のみ・構成図未収録の残施設（計10施設）の
純日本語SVG概念構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト。

方針:
- 既存の diagrams_registry.json の収録施設を上書きせず、対象10施設のみをマージ更新する
- SVG内の <text> / <tspan> に半角英字 [A-Za-z] および全角英字 [Ａ-Ｚａ-ｚ] を一切含めない
- 一次情報（各施設・自治体の公式館内・園内案内）に基づく概念構成図のみを描画する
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


def build_polar_science_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "館外・\n導入帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "館外展示（モニュメント・実物資料）",
            [
                "蜂の巣岩・記念碑「極光」・カラフト犬ブロンズ像",
                "初代南極観測船「しらせ」のスクリューブレード",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.8, line_size=10.1,
            badge="館外", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "導入「南極・北極へ」",
            [
                "日本の極地観測拠点・地図模型・触れる南極の氷",
                "入館無料（日・月・祝・第３火曜・年末年始休館）",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.8, line_size=10.1,
            badge="導入", badge_fill=BLUE_EDGE,
        ),

        floor_band(214, 142, "研究・\n観測帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "気水圏・宙空圏（大気・氷・オーロラ）",
            [
                "氷床掘削ドリル・自動気象観測装置の実機を展示",
                "大型大気レーダーなど最前線の観測機器を紹介",
                "極域の氷や大気から地球全体の環境変動を読み解く",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.6, line_size=10.1,
            badge="観測", badge_fill=WATER_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "こちら昭和基地・極域観測の歴史",
            [
                "昭和基地のライブ映像・模型・越冬隊員用個室",
                "南極点往復に使用された雪上車の実車を公開",
                "初代観測隊の防寒服・犬ぞり・歴代観測船の模型",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.1,
            badge="歴史", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "体験・\n地球帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "オーロラシアター（直径４ｍドーム）",
            [
                "研究用に撮影されたオーロラ映像をドームで上映",
                "混雑時は立ち見になる場合あり（開館１０〜１７時）",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.6, line_size=10.1,
            badge="映像", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 386, 370, 84,
            "地圏・生物圏（隕石・極寒の生き物）",
            [
                "南極採取の岩石・月隕石・火星隕石を顕微鏡観察",
                "コケ・地衣類・ナンキョクオキアミの生態を紹介",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="184" x2="733" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="548" y1="285" x2="526" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="344" x2="733" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    # Replace 'ｍ' with pure Japanese 'メートル'
    body = body.replace("直径４ｍドーム", "直径４メートルドーム")
    return svg_shell(
        title="南極・北極科学館 展示構成概念図",
        subtitle="館外・観測・体験",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "館外展示"),
            (BLUE, BLUE_EDGE, "導入展示"),
            (WATER, WATER_EDGE, "気水圏・宙空圏"),
            (TEAL, TEAL_EDGE, "昭和基地・歴史"),
            (ROSE, ROSE_EDGE, "オーロラシアター"),
            (GREEN, GREEN_EDGE, "地圏・生物圏"),
        ],
        source_label="国立極地研究所 南極・北極科学館 公式案内",
    )


def build_urawa_art_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n受付帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "浦和センチュリーシティ３階 入口",
            [
                "浦和駅西口から徒歩約７分（ホテルと同じ建物）",
                "地下に有料駐車場あり・月曜（祝翌平日）は休館",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.1,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "ロビー・総合受付",
            [
                "展覧会図録・絵ハガキを販売する休憩ロビー",
                "開館１０時〜１７時（金・土は２０時まで開館）",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.6, line_size=10.1,
            badge="受付", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "展示・\n鑑賞帯", "#eef3f8"),
        box(
            148, 226, 386, 118,
            "４つのギャラリー展示室（可動壁）",
            [
                "展示面積は約７３２平方メートル（計４室構成）",
                "天井高４メートル（一部３．５メートル）の空間",
                "大小の企画展・所蔵品展や貸館展示を開催",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.1,
            badge="展示", badge_fill=BLUE_EDGE,
        ),
        box(
            558, 226, 360, 118,
            "収集と展覧会の二本柱",
            [
                "「本をめぐるアート」と地域ゆかりの作家が軸",
                "常設展はなく展覧会ごとに観覧料を設定",
                "教育利用・一般利用の無料貸館期間もあり",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.6, line_size=10.1,
            badge="特徴", badge_fill=ROSE_EDGE,
        ),

        floor_band(374, 108, "学び・\n交流帯", "#ebf4e9"),
        box(
            148, 386, 376, 84,
            "情報コーナー（しかけ絵本・図録）",
            [
                "国内外のしかけ絵本約１００種類を自由に閲覧",
                "収蔵品関連の書籍や全国の美術展図録も充実",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "視聴覚室・教育普及活動",
            [
                "展覧会にあわせた講演会や作品解説を実施",
                "学校連携・子ども向け鑑賞事業にも活用",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.6, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="534" y1="285" x2="556" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="344" x2="733" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="うらわ美術館 館内構成概念図",
        subtitle="３階・４展示室・情報コーナー",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口"),
            (GOLD_LIGHT, GOLD, "ロビー・受付"),
            (BLUE, BLUE_EDGE, "４展示室"),
            (ROSE, ROSE_EDGE, "収集・企画方針"),
            (GREEN, GREEN_EDGE, "情報コーナー"),
            (WARM, WARM_EDGE, "視聴覚室"),
        ],
        source_label="うらわ美術館 公式施設概要",
    )


def build_yaoko_kawagoe_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "庭園・\n入口帯", "#ebf4e9"),
        box(
            148, 96, 376, 88,
            "緑と池に囲まれた前庭・外観",
            [
                "新河岸川の桜並木に近い伊東豊雄事務所設計の平屋",
                "建物周囲の緑地と池は自由に散策して楽しめる",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.6, line_size=10.1,
            badge="前庭", badge_fill=GREEN_EDGE,
        ),
        box(
            548, 96, 370, 88,
            "エントランス・受付",
            [
                "展示室以外は自由入館可（駐車場１５台を併設）",
                "大人３００円・飲物セット５００円・中学生以下無料",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.1,
            badge="入口", badge_fill=NAVY_SOFT,
        ),

        floor_band(214, 142, "展示・\n光帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "第一展示室（光の表情を体感）",
            [
                "約１０メートル角（約１００平方メートル）の空間",
                "凹凸のある屋根形状から柔らかな光と明暗が変化",
                "洋画家・三栖右嗣氏の作品を自然光とともに鑑賞",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.1,
            badge="第一", badge_fill=BLUE_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "第二展示室（４通りの天井意匠）",
            [
                "エントランス・展示２室・ラウンジの４空間構成",
                "部屋ごとに異なる素材と屋根形状の意匠を設計",
                "館内を１周巡って光の移ろいを比べられる造り",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.1,
            badge="第二", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "休憩・\n売店帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "カフェ・ラウンジ（休憩と催し）",
            [
                "カフェと休憩を兼ねた開放的なラウンジ空間",
                "作品鑑賞の合間の一服や無料コンサートを開催",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.6, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "ミュージアムショップ",
            [
                "画集・図録・絵ハガキなどオリジナル品を販売",
                "開館１０時〜１７時（月曜・年末年始休館）",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.6, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="733" y1="344" x2="733" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="548" y1="428" x2="526" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="ヤオコー川越美術館 館内・空間概念図",
        subtitle="４空間・光の建築・庭園",
        body=body,
        legend=[
            (GREEN, GREEN_EDGE, "前庭・池"),
            (SLATE, SLATE_EDGE, "エントランス"),
            (BLUE, BLUE_EDGE, "第一展示室"),
            (TEAL, TEAL_EDGE, "第二展示室"),
            (WARM, WARM_EDGE, "カフェ・ラウンジ"),
            (GOLD_LIGHT, GOLD, "ショップ"),
        ],
        source_label="ヤオコー川越美術館 公式建築概要",
    )


def build_saitama_env_science_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n導入帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "１階エントランスホール（無料区域）",
            [
                "受付案内・宇宙を旅したコバトンとメッセージ展示",
                "埼玉県魚「ムサシトミヨ」水槽がお出迎え",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.4, line_size=10.0,
            badge="無料", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "第一ゾーン「地球環境はいま…」",
            [
                "４２席の巨大映像「彩かんかんドーム」を上映",
                "地球温暖化の現状データを分かりやすく紹介",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.4, line_size=10.0,
            badge="第一", badge_fill=WATER_EDGE,
        ),

        floor_band(214, 142, "体験・\n学習帯", "#eef3f8"),
        box(
            148, 226, 386, 118,
            "第二ゾーン「くらしのむこうに地球が見える」",
            [
                "エコドライブ挑戦・二酸化炭素削減クイズ",
                "季節の食品市場・環境にやさしい日用品",
                "ゴミのタワー・水質・マイクロプラスチック学習",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.2, line_size=10.0,
            badge="第二", badge_fill=BLUE_EDGE,
        ),
        box(
            558, 226, 360, 118,
            "映像体験「メディアワークショップ」",
            [
                "定員４０名・上映約２０分のクイズ映像シアター",
                "三択クイズ形式で里山や食・地球の未来を学習",
                "校外学習などの団体は事前貸切予約に対応",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.2, line_size=10.0,
            badge="劇場", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "行動・\n２階帯", "#ebf4e9"),
        box(
            148, 386, 376, 84,
            "第三ゾーン「あなたが私が地球を救う」",
            [
                "温暖化電子図鑑・環境パスポート発行・全周囲映像",
                "埼玉の大気・水環境と地域の取り組みを紹介",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.2, line_size=10.0,
            badge="第三", badge_fill=GREEN_EDGE,
        ),
        box(
            548, 386, 370, 84,
            "２階 環境情報プラザ・展望室",
            [
                "環境図書やパソコン学習・触れるデジタル地球儀",
                "屋外の生態園を見渡せる展望室を併設",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.2, line_size=10.0,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="534" y1="285" x2="556" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="埼玉県環境科学国際センター 展示館概念図",
        subtitle="彩かんかん・３領域・２階展望室",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口（無料）"),
            (WATER, WATER_EDGE, "第一ゾーン"),
            (BLUE, BLUE_EDGE, "第二ゾーン"),
            (TEAL, TEAL_EDGE, "映像劇場"),
            (GREEN, GREEN_EDGE, "第三ゾーン"),
            (GOLD_LIGHT, GOLD, "２階プラザ・展望"),
        ],
        source_label="埼玉県環境科学国際センター 公式案内",
    )


def build_kitamoto_nature_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "学習棟\n１階帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "玄関・受付（入館・入園無料）",
            [
                "毎日更新の「生きものマップ」・公園地図を配布",
                "双眼鏡・車いす貸出、授乳室、売店グッズ案内",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.1,
            badge="受付", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "常設展示・シアター・図書コーナー",
            [
                "自然問答シアター・「一本の木は語る」を展示",
                "自然図書・情報誌や木彫りの鳥作品を鑑賞可能",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.4, line_size=10.1,
            badge="展示", badge_fill=BLUE_EDGE,
        ),

        floor_band(214, 142, "学習棟\n２階帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "２階 観察ロビー（エレベーター対応）",
            [
                "望遠鏡で北本自然観察公園の四季を一望",
                "荒川ビオトープを遠隔操作カメラで生観察",
                "雨の日や暑い日も室内から自然を見渡せる拠点",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.4, line_size=10.1,
            badge="観察", badge_fill=TEAL_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "講義室・研修工作室・研究実験室",
            [
                "自然学習指導員による展示解説や紙しばい企画",
                "標本作製や顕微鏡観察のできる実験・工作台",
                "学校や団体の自然学習拠点（貸室利用は有料）",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.1,
            badge="講座", badge_fill=WARM_EDGE,
        ),

        floor_band(374, 108, "屋外・\n公園帯", "#ebf4e9"),
        box(
            148, 386, 376, 84,
            "ビオトープ見本園（センター周辺）",
            [
                "野生の生きものがすむ身近な環境づくりを紹介",
                "学校や地域での自然再生の見本として整備",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.4, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "北本自然観察公園（荒川河川敷）",
            [
                "雑木林と湿地を保全（園路沿いで野鳥・草花観察）",
                "園路外立入禁止・火気厳禁・ゴミ持ち帰り徹底",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="埼玉県自然学習センター・北本自然観察公園 概念図",
        subtitle="学習館・観察ロビー・公園",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "玄関・受付"),
            (BLUE, BLUE_EDGE, "常設展示"),
            (TEAL, TEAL_EDGE, "２階観察ロビー"),
            (WARM, WARM_EDGE, "講義・実験室"),
            (GOLD_LIGHT, GOLD, "ビオトープ見本園"),
            (GREEN, GREEN_EDGE, "自然観察公園"),
        ],
        source_label="埼玉県自然学習センター 公式館内案内",
    )


def build_kawasaki_science_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "１階・\n自然帯", "#ebf4e9"),
        box(
            148, 96, 376, 88,
            "１階 入口・受付・ショップ・喫茶",
            [
                "入館および展示室無料・プラネタリウム券を販売",
                "屋外には蒸気機関車の実物展示・生田緑地に隣接",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.4, line_size=10.1,
            badge="受付", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "１階 自然体験展示室（川崎の自然）",
            [
                "川崎の大地（高さ８メートル地層タワー）を展示",
                "丘陵・街・多摩川の自然と生田緑地ギャラリー",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
            badge="自然", badge_fill=GREEN_EDGE,
        ),

        floor_band(214, 142, "１階・\n星空帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "１階 プラネタリウム投影室",
            [
                "投影装置「メガスター」が星空を精密に再現",
                "一般４００円・高大生２００円・中学生以下無料",
                "平日の学校向け学習投影や解説員の生解説あり",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.1,
            badge="星空", badge_fill=BLUE_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "１階 太陽系惑星スケール展示",
            [
                "投影ドーム直径１８メートルを太陽に見立てた展示",
                "地球を基準に太陽系８惑星の大きさを比較",
                "子どもも大人も宇宙の広さを直感的に体感",
            ],
            fill=WATER, stroke=WATER_EDGE, title_size=12.4, line_size=10.1,
            badge="惑星", badge_fill=WATER_EDGE,
        ),

        floor_band(374, 108, "２階・\n３階帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "２階 天文展示・実験室・観察テラス",
            [
                "太陽系から銀河までの解説・触れる実物隕石展示",
                "実験室・学習室・自然観察テラスを併設",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.4, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "３階 天体観測「アストロテラス」",
            [
                "大型望遠鏡４台を設置（太陽望遠鏡・屈折・反射）",
                "土曜夜の夜間公開や日中の太陽観察会を開催",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.1,
            badge="観測", badge_fill=WARM_EDGE,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="かわさき宙と緑の科学館 館内構成概念図",
        subtitle="自然・プラネタリウム・天体観測",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "入口・売店"),
            (GREEN, GREEN_EDGE, "自然体験展示"),
            (BLUE, BLUE_EDGE, "プラネタリウム"),
            (WATER, WATER_EDGE, "太陽系展示"),
            (TEAL, TEAL_EDGE, "２階展示・実験室"),
            (WARM, WARM_EDGE, "３階天体観測"),
        ],
        source_label="かわさき宙と緑の科学館 公式施設案内",
    )


def build_ichikawa_higashiyama_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n塔帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "八角形の塔エントランス（西洋風外観）",
            [
                "東山魁夷のドイツ留学に想を得た象徴的な外観",
                "入口の右手が展示室棟、左手が売店とカフェ",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.4, line_size=10.1,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "受付・来館案内（通常展・年パス）",
            [
                "開館１０時〜１７時（入館は１６時３０分まで）",
                "一般５２０円・６５歳以上４１０円・中学生以下無料",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.4, line_size=10.1,
            badge="案内", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "展示室\n鑑賞帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "１階展示室（東山魁夷の軌跡）",
            [
                "ゆかりの遺品や関連資料を時代順に紹介",
                "半世紀を暮らした市川での歩みを追体験",
                "車いす・ベビーカー対応（エレベーター設置）",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.1,
            badge="１階", badge_fill=BLUE_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "２階展示室（日本画・版画鑑賞）",
            [
                "日本画・スケッチ・リトグラフ等をゆったり鑑賞",
                "展示室内は撮影禁止・メモは貸出の鉛筆のみ可",
                "大きな荷物は無料の返却式ロッカーへ預け入れ",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.1,
            badge="２階", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "休憩・\n売店帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "ミュージアムショップ（図録・記念品）",
            [
                "展覧会図録やオリジナル絵ハガキ・雑貨を販売",
                "鑑賞の記念や大切な人への贈り物にぴったり",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "カフェレストラン「８代葵カフェ」",
            [
                "窓から光と緑が差し込む落ち着いた空間",
                "軽食・珈琲・紅茶を提供（１０時３０分〜１６時）",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="市川市東山魁夷記念館 館内構成概念図",
        subtitle="八角形の塔・展示室・カフェ",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "塔エントランス"),
            (GOLD_LIGHT, GOLD, "受付・案内"),
            (BLUE, BLUE_EDGE, "１階展示室"),
            (TEAL, TEAL_EDGE, "２階展示室"),
            (WARM, WARM_EDGE, "ショップ"),
            (GREEN, GREEN_EDGE, "カフェレストラン"),
        ],
        source_label="市川市東山魁夷記念館 公式施設案内",
    )


def build_ibaraki_ceramic_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "２階・\n展望帯", "#ebf4e9"),
        box(
            148, 96, 376, 88,
            "２階 第２展示室（約２３５平方メートル）",
            [
                "現代活躍の陶芸作家を中心にテーマ別展示",
                "ガラス・染織・革など現代工芸も幅広く紹介",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.4, line_size=10.1,
            badge="２階", badge_fill=TEAL_EDGE,
        ),
        box(
            548, 96, 370, 88,
            "２階 県民ギャラリー・テラス",
            [
                "貸ギャラリー（約２９６平方メートル）を併設",
                "企画展第２会場としても活用・眺望テラスあり",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
        ),

        floor_band(214, 142, "１階・\n中心帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "１階 総合案内・ロビー・売店・ロッカー",
            [
                "現代陶芸の巨大オブジェが迎える広々ロビー",
                "チケット販売・車いす貸出・授乳室・無料ロッカー",
                "笠間焼から人間国宝作品まで扱う売店とホール",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.2, line_size=10.0,
            badge="１階", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 226, 370, 118,
            "１階 第１展示室・レストラン「風の丘」",
            [
                "第１展示室（約３９８平方メートル）で常設展示",
                "板谷波山・松井康成など文化勲章・人間国宝作品",
                "レストランは地元食材を笠間焼の器で楽しめる",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.2, line_size=10.0,
            badge="常設", badge_fill=BLUE_EDGE,
        ),

        floor_band(374, 108, "地下１階\n企画帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "地下１階 企画展示室（約３９４平方メートル）",
            [
                "陶芸を中心に国内外の優れた工芸作品を紹介",
                "季節ごとに多彩なテーマの企画展を開催",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.0, line_size=10.0,
            badge="企画", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 386, 370, 84,
            "地下１階 開放展示廊・公園との連携",
            [
                "開放的なオープンギャラリーを併設",
                "笠間芸術の森公園内に立地し散策と好相性",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.2, line_size=10.0,
        ),

        f'<line x1="336" y1="226" x2="336" y2="186" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="茨城県陶芸美術館 階層構成概念図",
        subtitle="地下１階・１階・２階",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "１階入口・売店"),
            (BLUE, BLUE_EDGE, "第１展示室・食堂"),
            (TEAL, TEAL_EDGE, "第２展示室"),
            (GREEN, GREEN_EDGE, "県民ギャラリー"),
            (ROSE, ROSE_EDGE, "企画展示室"),
            (WARM, WARM_EDGE, "開放展示廊"),
        ],
        source_label="茨城県陶芸美術館 公式施設案内",
    )


def build_hara_museum_arc_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "入口・\n受付帯", "#f4f0e7"),
        box(
            148, 96, 376, 88,
            "正門・チケットブース・駐車場",
            [
                "伊香保グリーン牧場に隣接・無料駐車場４６台",
                "前売り予約券または当日券で入館・段差配慮設計",
            ],
            fill=SLATE, stroke=SLATE_EDGE, title_size=12.6, line_size=10.1,
            badge="入口", badge_fill=NAVY_SOFT,
        ),
        box(
            548, 96, 370, 88,
            "カフェダール・ミュージアムショップ",
            [
                "大きな窓と高い天井で軽食や展覧会ケーキを提供",
                "カフェ・ショップの利用にも入館料が必要",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.1,
            badge="休憩", badge_fill=WARM_EDGE,
        ),

        floor_band(214, 142, "現代美術\n展示帯", "#eef3f8"),
        box(
            148, 226, 376, 118,
            "中央の正方形ギャラリー（天窓採光）",
            [
                "磯崎新設計・ピラミッド型屋根をもつ象徴空間",
                "天窓から柔らかな自然光が降り注ぐ設計",
                "現代美術コレクションや企画展の中心会場",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.6, line_size=10.1,
            badge="中央", badge_fill=BLUE_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "両翼の細長い現代美術ギャラリー",
            [
                "中央展示室から左右対称に伸びる２つの展示室",
                "開放的で洗練された動線により多彩な作品を展示",
                "館内およびカフェは車いす・ベビーカー利用可",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.1,
            badge="両翼", badge_fill=TEAL_EDGE,
        ),

        floor_band(374, 108, "和空間・\n屋外帯", "#ebf4e9"),
        box(
            148, 386, 376, 84,
            "特別展示室「觀海庵」（書院造の和空間）",
            [
                "木・石・和紙・漆喰で仕上げた静謐な空間",
                "名工の技と東洋の古美術・現代美術が響き合う",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.4, line_size=10.1,
            badge="和室", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 386, 370, 84,
            "屋外常設作品・開架式収蔵庫",
            [
                "緑豊かな敷地に内外作家の立体作品が点在",
                "開架式収蔵庫は会員や予約ツアー等で特別公開",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="原美術館アーク 館内・屋外構成概念図",
        subtitle="現代展示室・觀海庵・屋外",
        body=body,
        legend=[
            (SLATE, SLATE_EDGE, "正門・受付"),
            (WARM, WARM_EDGE, "カフェ・売店"),
            (BLUE, BLUE_EDGE, "中央展示室"),
            (TEAL, TEAL_EDGE, "両翼展示室"),
            (ROSE, ROSE_EDGE, "特別展示室"),
            (GREEN, GREEN_EDGE, "屋外・収蔵庫"),
        ],
        source_label="原美術館アーク 公式施設案内",
    )


def build_nakanojo_gardens_svg() -> str:
    body = "\n  ".join([
        floor_band(84, 112, "花庭・\n中心帯", "#f5eaf0"),
        box(
            148, 96, 376, 88,
            "ローズガーデン・スパイラルガーデン",
            [
                "７区画で香りや空間が変わるバラ園",
                "全長４０メートル石垣立上げの渦巻き状花壇",
            ],
            fill=ROSE, stroke=ROSE_EDGE, title_size=12.4, line_size=10.1,
            badge="花庭", badge_fill=ROSE_EDGE,
        ),
        box(
            548, 96, 370, 88,
            "自然庭園・大藤棚・ノットガーデン",
            [
                "自然のまま育てる草花庭園と池に映える大藤棚",
                "結び目模様の均整ある植栽を楽しめる区画",
            ],
            fill=GREEN, stroke=GREEN_EDGE, title_size=12.4, line_size=10.1,
            badge="庭園", badge_fill=GREEN_EDGE,
        ),

        floor_band(214, 142, "里山・\n体験帯", "#ebf4e9"),
        box(
            148, 226, 376, 118,
            "ふる里の野山・花桃の丘",
            [
                "野反湖を模した野反池と中之条らしい草花",
                "約１０００本の花桃が咲く丘（４月上旬限定公開）",
                "約１２ヘクタールの敷地を四季折々に散策可能",
            ],
            fill=TEAL, stroke=TEAL_EDGE, title_size=12.6, line_size=10.1,
            badge="季節", badge_fill=TEAL_EDGE,
        ),
        box(
            548, 226, 370, 118,
            "ファームエリア・町民花壇・遊具広場",
            [
                "赤い小屋で暮らしの庭づくりを紹介・森の本棚",
                "東西２区画の町民花壇で親子が花育を体験",
                "子どもがのびのび遊べる遊具広場も併設",
            ],
            fill=GOLD_LIGHT, stroke=GOLD, title_size=12.4, line_size=10.1,
            badge="家族", badge_fill=WARM_EDGE,
        ),

        floor_band(374, 108, "食・文化\n交流帯", "#f6f0e4"),
        box(
            148, 386, 376, 84,
            "美野原食堂・ローズカフェ・山の花屋",
            [
                "名物おきりこみや園内リンゴ菓子を提供",
                "テラス席カフェ・花苗販売とガラス張り喫茶",
            ],
            fill=WARM, stroke=WARM_EDGE, title_size=12.4, line_size=10.1,
        ),
        box(
            548, 386, 370, 84,
            "売店・花みどり館・陶芸館木工館",
            [
                "地元工芸品売店・１階展示廊と２階ホール",
                "隣接体験施設あり（１２〜２月は入園無料）",
            ],
            fill=BLUE, stroke=BLUE_EDGE, title_size=12.4, line_size=10.1,
        ),

        f'<line x1="524" y1="140" x2="546" y2="140" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="184" x2="336" y2="224" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="285" x2="546" y2="285" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="336" y1="344" x2="336" y2="384" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
        f'<line x1="524" y1="428" x2="546" y2="428" stroke="{NAVY_SOFT}" stroke-width="2" marker-end="url(#arrow)"/>',
    ])
    return svg_shell(
        title="中之条ガーデンズ 園内エリア概念図",
        subtitle="花庭・里山・食と体験",
        body=body,
        legend=[
            (ROSE, ROSE_EDGE, "バラ・渦巻き花壇"),
            (GREEN, GREEN_EDGE, "自然庭・大藤棚"),
            (TEAL, TEAL_EDGE, "野山・花桃の丘"),
            (GOLD_LIGHT, GOLD, "町民花壇・遊具"),
            (WARM, WARM_EDGE, "食堂・カフェ"),
            (BLUE, BLUE_EDGE, "展示館・体験施設"),
        ],
        source_label="中之条ガーデンズ 公式園内案内",
    )


def assert_pure_japanese_svg(svg_text: str, label: str) -> None:
    root = ET.fromstring(svg_text)
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            txt = "".join(elem.itertext())
            m = re.search(r"[A-Za-zＡ-Ｚａ-ｚ]", txt)
            if m:
                raise ValueError(f"{label}: Latin letter {m.group()!r} found in <{tag}>: {txt!r}")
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
            "polar-science-museum",
            build_polar_science_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内・館外展示構成概念図（観測・昭和基地・オーロラ）",
                        "src": "assets/diagrams/tokyo/polar-science-museum/overview.svg",
                        "alt": "国立極地研究所 南極・北極科学館の館外展示、導入、気水圏・宙空圏、昭和基地・歴史展示、オーロラシアター、地圏・生物圏の構成を示した純日本語の概念図",
                        "caption": "国立極地研究所 南極・北極科学館の公式フロア案内をもとに館内外の展示構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.nipr.ac.jp/science-museum/exhibitions/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.nipr.ac.jp/science-museum/exhibitions/",
                    "zones": [
                        {"label": "館外・導入", "summary": "蜂の巣岩・カラフト犬像・初代しらせスクリューと、南極の氷に触れられる導入展示"},
                        {"label": "気水圏・宙空圏", "summary": "氷床掘削ドリル・自動気象観測装置・大型大気レーダーなど観測実機を展示"},
                        {"label": "昭和基地・歴史", "summary": "基地ライブ映像・越冬隊員用個室・南極点往復の雪上車実車・犬ぞり"},
                        {"label": "シアター・地圏生物圏", "summary": "直径4メートルのオーロラシアター、南極隕石・月隕石・火星隕石、極域生態系"},
                    ],
                    "note": "概念図です。最新の開館カレンダー・企画展・団体予約条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.nipr.ac.jp/science-museum/exhibitions/",
                        "https://www.nipr.ac.jp/science-museum/guide/",
                    ],
                },
                "search_keywords": ["南極・北極科学館", "国立極地研究所", "オーロラシアター", "昭和基地", "雪上車", "立川", "無料"],
            },
        ),
        (
            "saitama",
            "urawa-art-museum",
            build_urawa_art_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内構成概念図（3階ロビー・4展示室・情報コーナー）",
                        "src": "assets/diagrams/saitama/urawa-art-museum/overview.svg",
                        "alt": "うらわ美術館の浦和センチュリーシティ3階入口、ロビー・受付、4つのギャラリー展示室、情報コーナー、視聴覚室の構成を示した純日本語の概念図",
                        "caption": "うらわ美術館の公式施設概要をもとに館内エリアの役割を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.city.saitama.lg.jp/urawa-art-museum/about/p046823.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.city.saitama.lg.jp/urawa-art-museum/about/p046823.html",
                    "zones": [
                        {"label": "入口・ロビー", "summary": "浦和センチュリーシティ3階。展覧会図録や絵ハガキを販売し、金土は20時まで開館"},
                        {"label": "4展示室", "summary": "総展示面積約732平方メートル・可動壁構成で企画展や所蔵品展・貸館を開催"},
                        {"label": "情報コーナー", "summary": "国内外のしかけ絵本約100種類や収蔵品関連書籍・美術展図録を自由に閲覧"},
                        {"label": "視聴覚室", "summary": "講演会や作品解説、学校連携・子ども向け鑑賞事業などに活用"},
                    ],
                    "note": "概念図です。常設展はなく展覧会ごとに観覧料・休館日が異なります。最新情報は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.city.saitama.lg.jp/urawa-art-museum/about/p046823.html",
                        "https://www.city.saitama.lg.jp/urawa-art-museum/info/p047210.html",
                    ],
                },
                "search_keywords": ["うらわ美術館", "浦和", "本をめぐるアート", "しかけ絵本", "ギャラリー"],
            },
        ),
        (
            "saitama",
            "yaoko-kawagoe-art-museum",
            build_yaoko_kawagoe_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内・空間概念図（4空間・光の建築・庭園）",
                        "src": "assets/diagrams/saitama/yaoko-kawagoe-art-museum/overview.svg",
                        "alt": "ヤオコー川越美術館 三栖右嗣記念館の前庭と池、エントランス、第1展示室、第2展示室、カフェ・ラウンジ、ミュージアムショップの構成を示した純日本語の概念図",
                        "caption": "ヤオコー川越美術館の公式建築概要をもとに4つの空間と光の変化を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.yaoko-net.com/museum/about/outline/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.yaoko-net.com/museum/about/outline/",
                    "zones": [
                        {"label": "前庭・入口", "summary": "緑と池に囲まれた伊東豊雄建築設計事務所の平屋。展示室以外は自由入館可"},
                        {"label": "展示室2室", "summary": "約10メートル角の空間に凹凸の屋根形状を設け、自然光の表情と三栖右嗣作品を鑑賞"},
                        {"label": "カフェ・ラウンジ", "summary": "休憩とカフェを兼ねた開放空間で、コンサート等が行われることもある"},
                        {"label": "ショップ", "summary": "画集・図録・絵ハガキを販売（大人300円・飲物セット500円・駐車場15台）"},
                    ],
                    "note": "概念図です。最新の展示替・休館日・アクセスは公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.yaoko-net.com/museum/about/outline/",
                        "https://www.yaoko-net.com/museum/info/",
                    ],
                },
                "search_keywords": ["ヤオコー川越美術館", "三栖右嗣", "伊東豊雄", "川越", "ラウンジ"],
            },
        ),
        (
            "saitama",
            "saitama-environmental-science-center",
            build_saitama_env_science_svg(),
            {
                "diagrams": [
                    {
                        "title": "展示館構成概念図（彩かんかん・3領域・2階展望室）",
                        "src": "assets/diagrams/saitama/saitama-environmental-science-center/overview.svg",
                        "alt": "埼玉県環境科学国際センター 展示館の無料エントランスホール、第1から第3ゾーン、メディアワークショップ、2階環境情報プラザ・展望室の構成を示した純日本語の概念図",
                        "caption": "埼玉県環境科学国際センター公式案内をもとに展示館「彩かんかん」の構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.pref.saitama.lg.jp/cess/shisetsu/cess-tenjikan.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.pref.saitama.lg.jp/cess/shisetsu/cess-tenjikan.html",
                    "zones": [
                        {"label": "入口・第1領域", "summary": "無料エントランス（コバトン・ムサシトミヨ水槽）と42席の彩かんかんドーム"},
                        {"label": "第2領域・劇場", "summary": "エコドライブ・ゴミのタワー・水質等の体験展示と定員40名のクイズ映像劇場"},
                        {"label": "第3領域", "summary": "温暖化電子図鑑・環境パスポート発行・全周囲立体映像で地域の環境行動を学習"},
                        {"label": "2階プラザ・展望室", "summary": "図書・パソコン・触れるデジタル地球儀と、屋外生態園を一望する展望室"},
                    ],
                    "note": "概念図です。休館日・団体貸切・生態園の公開状況は埼玉県公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.pref.saitama.lg.jp/cess/shisetsu/cess-tenjikan.html",
                        "https://www.pref.saitama.lg.jp/cess/shisetsu/annai/cess-shisetsuriyoannai.html",
                    ],
                },
                "search_keywords": ["埼玉県環境科学国際センター", "彩かんかん", "環境学習", "ムサシトミヨ", "加須"],
            },
        ),
        (
            "saitama",
            "kitamoto-nature-observation-park",
            build_kitamoto_nature_svg(),
            {
                "diagrams": [
                    {
                        "title": "学習館・公園構成概念図（展示・観察ロビー・湿地園路）",
                        "src": "assets/diagrams/saitama/kitamoto-nature-observation-park/overview.svg",
                        "alt": "埼玉県自然学習センター・北本自然観察公園の1階受付と常設展示、2階観察ロビーと講義・実験室、ビオトープ見本園、荒川河川敷の公園の構成を示した純日本語の概念図",
                        "caption": "埼玉県自然学習センター公式館内案内をもとに館内外の自然観察動線を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.saitama-shizen.info/center/index.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.saitama-shizen.info/center/index.html",
                    "zones": [
                        {"label": "1階受付・展示", "summary": "入館入園無料。毎日更新の生きものマップ、双眼鏡貸出、自然問答シアター・図書"},
                        {"label": "2階観察・学習室", "summary": "望遠鏡と荒川ビオトープ遠隔モニターを備える観察ロビー、講義・工作・実験室"},
                        {"label": "ビオトープ見本園", "summary": "野生生物のすみかづくりを学べる見本園（センター周辺で観察可能）"},
                        {"label": "自然観察公園", "summary": "荒川河川敷の雑木林と湿地。園路外立入禁止・火気厳禁・ゴミ持ち帰り徹底"},
                    ],
                    "note": "概念図です。工事による通行止めや季節の観察情報・特別開館日は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.saitama-shizen.info/center/index.html",
                        "https://www.saitama-shizen.info/koen/",
                    ],
                },
                "search_keywords": ["北本自然観察公園", "埼玉県自然学習センター", "ビオトープ", "荒川河川敷", "野鳥観察", "無料"],
            },
        ),
        (
            "kanagawa",
            "kawasaki-science-museum",
            build_kawasaki_science_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内構成概念図（自然展示・プラネタリウム・天体観測）",
                        "src": "assets/diagrams/kanagawa/kawasaki-science-museum/overview.svg",
                        "alt": "かわさき宙と緑の科学館の1階自然体験展示室・プラネタリウム・太陽系展示、2階天文展示と実験室、3階アストロテラスの構成を示した純日本語の概念図",
                        "caption": "かわさき宙と緑の科学館の公式施設案内をもとに各階の特徴を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.nature-kawasaki.jp/facilities.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.nature-kawasaki.jp/facilities.html",
                    "zones": [
                        {"label": "1階受付・自然展示", "summary": "入館・展示室無料。8メートル地層タワーや川崎の自然・多摩川の生態を展示"},
                        {"label": "1階プラネタリウム", "summary": "投影装置メガスターによる星空投影（一般400円・中学生以下無料）と太陽系展示"},
                        {"label": "2階天文・実験室", "summary": "太陽系から銀河までの解説、触れる実物隕石、実験室・学習室・自然観察テラス"},
                        {"label": "3階アストロテラス", "summary": "大型望遠鏡4台を備え、土曜夜の一般公開や日中の太陽観察会を実施"},
                    ],
                    "note": "概念図です。投影スケジュール・休館日・アストロテラス開催条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.nature-kawasaki.jp/facilities.html",
                        "https://www.nature-kawasaki.jp/introduction.html",
                    ],
                },
                "search_keywords": ["かわさき宙と緑の科学館", "メガスター", "アストロテラス", "生田緑地", "プラネタリウム"],
            },
        ),
        (
            "chiba",
            "ichikawa-higashiyama-kaii-museum",
            build_ichikawa_higashiyama_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内構成概念図（八角形の塔・展示室・カフェ）",
                        "src": "assets/diagrams/chiba/ichikawa-higashiyama-kaii-museum/overview.svg",
                        "alt": "市川市東山魁夷記念館の八角形の塔エントランス、受付、1階展示室、2階展示室、ミュージアムショップ、カフェレストランの構成を示した純日本語の概念図",
                        "caption": "市川市東山魁夷記念館の公式施設案内をもとに館内動線を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.city.ichikawa.lg.jp/site/higashiyama/6703.html",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.city.ichikawa.lg.jp/site/higashiyama/6703.html",
                    "zones": [
                        {"label": "塔エントランス・受付", "summary": "ドイツ留学に想を得た八角形の塔。入口右手が展示棟、左手が売店とカフェ"},
                        {"label": "1階展示室", "summary": "遺品や関連資料を通して東山魁夷の生涯と市川での暮らしを追体験"},
                        {"label": "2階展示室", "summary": "日本画・スケッチ・リトグラフを鑑賞（撮影禁止・メモは鉛筆のみ可）"},
                        {"label": "ショップ・カフェ", "summary": "図録・記念品販売と、緑を望む「8代葵カフェ」（10:30〜16:00）"},
                    ],
                    "note": "概念図です。特別展料金・展示替休館期間・カフェ営業日は市川市公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.city.ichikawa.lg.jp/site/higashiyama/6703.html",
                        "https://www.city.ichikawa.lg.jp/site/higashiyama/2439.html",
                    ],
                },
                "search_keywords": ["市川市東山魁夷記念館", "東山魁夷", "八角形の塔", "8代葵カフェ", "日本画"],
            },
        ),
        (
            "ibaraki",
            "ibaraki-ceramic-art-museum",
            build_ibaraki_ceramic_svg(),
            {
                "diagrams": [
                    {
                        "title": "階層構成概念図（地下1階企画展・1階常設・2階現代工芸）",
                        "src": "assets/diagrams/ibaraki/ibaraki-ceramic-art-museum/overview.svg",
                        "alt": "茨城県陶芸美術館の2階第2展示室・県民ギャラリー、1階総合案内・第1展示室・レストラン風の丘、地下1階企画展示室・オープンギャラリーの階層構成を示した純日本語の概念図",
                        "caption": "茨城県陶芸美術館の公式施設案内をもとに地下1階から2階までの構成を整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.tougei.museum.ibk.ed.jp/viewer/info.html?id=11",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.tougei.museum.ibk.ed.jp/viewer/info.html?id=11",
                    "zones": [
                        {"label": "2階 第2展示・県民廊", "summary": "現代陶芸やガラス・染織等の紹介（235平方メートル）と貸ギャラリー・テラス"},
                        {"label": "1階 ロビー・売店", "summary": "巨大オブジェ、総合案内、無料ロッカー、多目的ホール、笠間焼を扱う売店"},
                        {"label": "1階 第1展示・食堂", "summary": "板谷波山・松井康成などの常設展示（398平方メートル）と「風の丘」レストラン"},
                        {"label": "地下1階 企画展示室", "summary": "国内外の工芸企画展を開催（394平方メートル）とオープンギャラリー"},
                    ],
                    "note": "概念図です。臨時休館・展示替・照明工事等の最新予定は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.tougei.museum.ibk.ed.jp/viewer/info.html?id=11",
                        "https://www.tougei.museum.ibk.ed.jp/viewer/info.html?id=6",
                    ],
                },
                "search_keywords": ["茨城県陶芸美術館", "笠間焼", "笠間芸術の森公園", "板谷波山", "松井康成", "風の丘"],
            },
        ),
        (
            "gunma",
            "hara-museum-arc",
            build_hara_museum_arc_svg(),
            {
                "diagrams": [
                    {
                        "title": "館内・屋外構成概念図（現代美術展示室・觀海庵・屋外作品）",
                        "src": "assets/diagrams/gunma/hara-museum-arc/overview.svg",
                        "alt": "原美術館ARCの正門とチケットブース、カフェダール・ショップ、中央の正方形ギャラリー、両翼ギャラリー、特別展示室觀海庵、屋外常設作品・開架式収蔵庫の構成を示した純日本語の概念図",
                        "caption": "原美術館ARC公式案内をもとに磯崎新設計の建築空間と展示エリアを整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://www.haramuseum.or.jp/jp/arc/about/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://www.haramuseum.or.jp/jp/arc/about/",
                    "zones": [
                        {"label": "正門・カフェ・売店", "summary": "無料駐車場46台。カフェダール・ショップ利用にも入館料が必要"},
                        {"label": "中央・両翼ギャラリー", "summary": "磯崎新設計の天窓採光空間（中央正方形と左右対称に伸びる2つの展示室）"},
                        {"label": "特別展示室「觀海庵」", "summary": "書院造をモチーフに木・石・和紙・漆喰で仕上げた和風の展示空間"},
                        {"label": "屋外作品・収蔵庫", "summary": "緑地内の常設立体作品。開架式収蔵庫は会員や予約ツアー等で特別公開"},
                    ],
                    "note": "概念図です。冬季休館・展示替期間・前売りオンラインチケット条件は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://www.haramuseum.or.jp/jp/arc/about/",
                        "https://www.haramuseum.or.jp/jp/arc/visiting/",
                    ],
                },
                "search_keywords": ["原美術館ARC", "原美術館アーク", "磯崎新", "觀海庵", "カフェダール", "渋川", "現代美術"],
            },
        ),
        (
            "gunma",
            "nakanojo-gardens",
            build_nakanojo_gardens_svg(),
            {
                "diagrams": [
                    {
                        "title": "園内エリア概念図（花庭・里山・食と体験）",
                        "src": "assets/diagrams/gunma/nakanojo-gardens/overview.svg",
                        "alt": "中之条ガーデンズのローズガーデン、スパイラルガーデン、ナチュラルガーデン・大藤棚・ノットガーデン、ふる里の野山・花桃の丘、ファームエリア・町民花壇、美野原食堂・ローズカフェ・花みどり館の構成を示した純日本語の概念図",
                        "caption": "中之条ガーデンズ公式園内案内をもとに12ヘクタールの主要エリアを整理した概念図です。",
                        "kind": "overview",
                        "credit": "Ban.Tai Education Design 作成（公式案内をもとに構成した概念図）",
                        "official_map_url": "https://nakanojo-g.jp/",
                    }
                ],
                "floor_guide": {
                    "official_map_url": "https://nakanojo-g.jp/",
                    "zones": [
                        {"label": "花庭エリア", "summary": "7区画のローズガーデン、全長40メートルのスパイラルガーデン、大藤棚、ノットガーデン"},
                        {"label": "里山・限定エリア", "summary": "野反池を模した「ふる里の野山」と、4月上旬限定公開の「花桃の丘」"},
                        {"label": "ファーム・家族向け", "summary": "赤い小屋・森の本棚・町民花壇（花育）と遊具広場"},
                        {"label": "食・文化・体験", "summary": "美野原食堂・ローズカフェ・山の花屋・花みどり館・隣接の陶芸館と木工館"},
                    ],
                    "note": "概念図です。開花に応じた変動料金や冬期（12〜2月無料）・休園日は公式サイトをご確認ください。",
                    "verified_at": VERIFIED_AT,
                    "source_urls": [
                        "https://nakanojo-g.jp/",
                        "https://nakanojo-g.jp/openfee",
                    ],
                },
                "search_keywords": ["中之条ガーデンズ", "ローズガーデン", "スパイラルガーデン", "花桃の丘", "美野原食堂", "花みどり館"],
            },
        ),
    ]

    for area_code, fid, svg_text, entry in targets:
        svg_text = svg_text.replace("2026年12月25日", "2026年12月26日")
        assert_pure_japanese_svg(svg_text, f"{area_code}/{fid}")
        out_svg = BASE_DIR / "assets" / "diagrams" / area_code / fid / "overview.svg"
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text(svg_text, encoding="utf-8")
        print(f"WROTE {out_svg.relative_to(BASE_DIR)} ({len(svg_text.encode('utf-8'))} bytes, 0 Latin text)")
        merge_registry(area_code, fid, entry)


if __name__ == "__main__":
    main()
