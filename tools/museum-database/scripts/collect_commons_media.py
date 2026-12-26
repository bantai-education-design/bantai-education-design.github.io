#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikimedia Commons から権利確認済みの多角的な実景写真（外観・館内・展示・庭園・設備等）を収集し、
tools/museum-database/data/areas/tokyo/media_registry.json を生成するスクリプト。

方針:
- 採用ライセンスは CC0 / CC BY / CC BY-SA / Public domain / PD のみ（NC / ND / 権利不明は除外）
- 作者・ライセンス・ライセンスURL・Commons個別ファイルページURLを全件記録
- 人物アップ・ロゴ・ポスター・駅名標・無関係施設などのノイズを除外
- 各施設ごとにメイン1枚（横長の外観・代表風景優先）＋ギャラリー最大6枚（観点を分散選出）
- ローカル自作撮影 WebP（assets/images/tokyo/{id}/main.webp）は csv_to_json.py 側で最優先上書き
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AREA_CONFIG: dict[str, tuple[str, str]] = {
    "tokyo": ("tokyo_100_master.csv", "東京都"),
    "saitama": ("saitama_30_master.csv", "埼玉県"),
    "kanagawa": ("kanagawa_30_master.csv", "神奈川県"),
    "chiba": ("chiba_30_master.csv", "千葉県"),
    "ibaraki": ("ibaraki_20_master.csv", "茨城県"),
    "tochigi": ("tochigi_20_master.csv", "栃木県"),
    "gunma": ("gunma_20_master.csv", "群馬県"),
}
CSV_PATH = ROOT / "data" / "source" / "tokyo_100_master.csv"
OUT_PATH = ROOT / "data" / "areas" / "tokyo" / "media_registry.json"

USER_AGENT = "BanTaiMuseumMediaCollector/1.0 (https://bantai-education-design.github.io/; educational database)"

ACCEPTED_LICENSE_RE = re.compile(
    r"^(?:CC0|CC[- ]BY(?:-SA)?(?:[- ]\d|$| )|\bPublic domain\b|\bPD\b)",
    re.IGNORECASE,
)
REJECTED_LICENSE_RE = re.compile(r"\b(?:NC|ND|NonCommercial|NoDerivs|Fair use)\b", re.IGNORECASE)

ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}

NOISE_FILE_RE = re.compile(
    r"(?:logo|emblem|seal|coat[ _]of[ _]arms|flag[ _]of|icon|symbol|poster|flyer|leaflet|"
    r"ticket|brochure|pamphlet|stamp|qrcode|qr[ _]code|barcode|fire[ _]alarm|vending|"
    r"manhole|station[ _]sign|bus[ _]stop|parking|portrait[ _]of|signature|autograph|"
    r"grave|tomb|location[ _]map|blank[ _]map|locator[ _]map|prefectures[ _]of|"
    r"tokyo[ _]wards|bunkyo[ _]civic[ _]center|commons-logo|wikidata|nuvola|ambox|"
    r"crystal[ _]clear|red[ _]pog|green[ _]pog|blue[ _]pog|question[ _]book|edit-clear|"
    r"wikimedia|stub|diagram[ _]of|disambig|padlock|info[ _]non-talk|clock[ _]tower|"
    r"press[ _]conference|premiere|red[ _]carpet|breeding[ _]staff|avatar[ _]the[ _]way|"
    r"interview|politician|station-1|ryogoku[ _]station|"
    r"火災報知|消火栓|トイレ|自動販売機|駅名標|案内板.*トイレ|ロゴ|紋章|切符|パンフレット|"
    r"ポスター|チラシ|印章|記念碑のみ|マンホール|郵便ポスト|自販機|駐車場)",
    re.IGNORECASE,
)

GENERIC_BAD_CATEGORIES = {
    "Money",
    "Science museums",
    "Ginza",
    "Kodaira, Tokyo",
    "Tokyo",
    "Japan",
    "Museums in Tokyo",
    "Art museums in Tokyo",
    "The University Museum, The University of Tokyo",
    "Saitama Prefecture",
    "Kanagawa Prefecture",
    "Chiba Prefecture",
    "Museums in Saitama Prefecture",
    "Museums in Kanagawa Prefecture",
    "Museums in Chiba Prefecture",
    "Yokohama",
    "Saitama",
    "Chiba",
    "Noda, Chiba",
    "Sakura, Chiba",
    "Hakone, Kanagawa",
    "Kamakura, Kanagawa",
    "Ibaraki Prefecture",
    "Tochigi Prefecture",
    "Gunma Prefecture",
    "Takasaki, Gunma",
    "Museums in Ibaraki Prefecture",
    "Museums in Tochigi Prefecture",
    "Museums in Gunma Prefecture",
    "Mito, Ibaraki",
    "Tsukuba",
    "Utsunomiya",
    "Nikko",
    "Ashikaga",
    "Maebashi",
    "Takasaki",
    "Tomioka, Gunma",
}

FACILITY_REJECT_RE: dict[str, re.Pattern] = {
    "ishikawa-brewery-tour": re.compile(r"ry[oō]goku|両国|station", re.IGNORECASE),
    "tobacco-and-salt-museum": re.compile(r"shibuya|渋谷", re.IGNORECASE),
    "national-archives-of-japan": re.compile(r"tsukuba|つくば", re.IGNORECASE),
    "polar-science-museum": re.compile(r"japanese[ _]literature|国文学研究資料館", re.IGNORECASE),
    "seiko-museum-ginza": re.compile(r"^\s*file:\d{6}[ _]ginza|ginza[ _]tokyo[ _]japan", re.IGNORECASE),
    "aqua-park-shinagawa": re.compile(r"press[ _]conference|avatar", re.IGNORECASE),
    "sunshine-aquarium": re.compile(r"breeding[ _]staff", re.IGNORECASE),
    "tokyo-water-science-museum": re.compile(r"tokyo[ _]science[ _]pavilion", re.IGNORECASE),
    "boj-currency-museum": re.compile(r"euro[ _]coins|dollar|pound|signboard", re.IGNORECASE),
    "suntory-musashino-brewery": re.compile(r"malts[ _]beer\.jpg$|fuchu\.okashi", re.IGNORECASE),
    "kuroneko-yamato-museum": re.compile(
        r"notice \d|power supply port|cooler box switch|cooler box lock|attempted delivery notice",
        re.IGNORECASE,
    ),
    "yokohama-english-garden": re.compile(r"かかし", re.IGNORECASE),
    "yatsuhigata-nature-center": re.compile(
        r"aerial photograph\.19|elaphe climacophora|amusement park|banner cropped",
        re.IGNORECASE,
    ),
    "shibuya-fureai-botanical-center": re.compile(
        r"20211219botanical[ _]garden[ _]fureai[ _]18",
        re.IGNORECASE,
    ),
    "fujiko-f-fujio-museum": re.compile(
        r"kawasakicitybus|登戶車站|ジャイアン|ラーメン|任意門|lawson|noborito|station[ _]board",
        re.IGNORECASE,
    ),
    "chiba-city-museum-of-science": re.compile(r"vhd[ _]media", re.IGNORECASE),
    "nikko-natural-science-museum": re.compile(r"government[ _]officials", re.IGNORECASE),
    "bato-hiroshige-museum": re.compile(
        r"tokaido[ _]hiroshige|shizuoka|yui,\s*shimizu",
        re.IGNORECASE,
    ),
    "kiryugaoka-zoo": re.compile(
        r"banner|遊園地|amusement[ _]park|c12[ _]49|モノレール",
        re.IGNORECASE,
    ),
    "nikko-botanical-garden": re.compile(r"futarasan[ _]shrine|koishikawa", re.IGNORECASE),
    "yomiuriland": re.compile(r"precure|pokepark|poké|kisss|logo|character|anime|keio-yomiuri|stone[ _]sign|sekkoku|-sta|がんばろう|復興|6964240757|keioguchi", re.IGNORECASE),
    "tokyo-mega-illumi": re.compile(r"1989|fanfare|ファンファーレ|jockey|horse[ _]race|betting|馬券|ボックス|ウマタセーヌ|ticket|station", re.IGNORECASE),
    "seibuen-amusement-park": re.compile(r"競輪|keirin|sanrio|station|seibu[ _]101", re.IGNORECASE),
    "chiba-port-park": re.compile(r"baseball", re.IGNORECASE),
    "mahoba-no-mori": re.compile(r"banner|tano[ _]banner", re.IGNORECASE),
    "laran-fujioka": re.compile(r"\.pdf$|ndl|新聞", re.IGNORECASE),
}

SKIP_SUBCAT_RE = re.compile(
    r"(?:people|portrait|person|logo|seal|sign|poster|ticket|stamp|staff|curator|"
    r"director|event|ceremony|concert|rally|protest|accident|fire|construction|damage|"
    r"grave|tomb|book|publication|unidentified|map of japan|flags|icons|media)",
    re.IGNORECASE,
)

GOOD_SUBCAT_RE = re.compile(
    r"(?:building|exterior|interior|exhibit|collection|gallery|garden|park|pond|flower|"
    r"cherry|autumn|night|gate|entrance|hall|wing|room|animal|mammal|bird|fish|aquarium|"
    r"tank|plant|greenhouse|view|front|courtyard|plaza|aircraft|hangar|train|car|brewery|"
    r"factory|planetarium|telescope|science|statue|sculpture|model|bridge|teahouse)",
    re.IGNORECASE,
)

# CSV表記と日本語Wikipedia記事名・Commonsカテゴリ名が異なる施設向けの上書き表
WIKIPEDIA_TITLE_OVERRIDES: dict[str, str] = {
    "edo-tokyo-open-air-architectural-museum": "江戸東京たてもの園",
    "boj-currency-museum": "日本銀行金融研究所貨幣博物館",
    "taito-shitamachi-museum": "したまちミュージアム",
    "nmwa": "国立西洋美術館",
    "momat": "東京国立近代美術館",
    "nact": "国立新美術館",
    "mot-tokyo": "東京都現代美術館",
    "topmuseum": "東京都写真美術館",
    "showa-kinen-park": "国営昭和記念公園",
    "jindai-botanical-gardens": "神代植物公園",
    "koishikawa-botanical-garden": "東京大学大学院理学系研究科附属植物園",
    "suntory-musashino-brewery": "サントリー武蔵野ビール工場",
    "kewpie-mayo-terrace": "マヨテラス",
    "ishikawa-brewery-tour": "石川酒造",
    "jal-sky-museum": "JAL工場見学",
    "ana-blue-hangar-tour": "ANA Blue Hangar Tour",
    "kuroneko-yamato-museum": "クロネコヤマトミュージアム",
    "ntt-history-center": "NTT技術史料館",
    "gas-science-center": "がすてなーに ガスの科学館",
    "ad-museum-tokyo": "アドミュージアム東京",
    "postal-museum-japan": "郵政博物館 (日本)",
    "polar-science-museum": "南極・北極科学館",
    "planetaria-tokyo": "コニカミノルタプラネタリアTOKYO",
    "cosmo-planetarium-shibuya": "コスモプラネタリウム渋谷",
    "galaxcity": "ギャラクシティ",
    "aqua-park-shinagawa": "マクセル アクアパーク品川",
    "shinagawa-historical-museum": "品川歴史館",
    "waseda-aizu-museum": "會津八一記念博物館",
    "kokugakuin-university-museum": "國學院大學博物館",
    "higashimurayama-furusato-museum": "東村山ふるさと歴史館",
    "kodaira-suzuki-site-museum": "小平市鈴木遺跡資料館",
    "tokyo-medicinal-plants-garden": "東京都薬用植物園",
    "takao-komagino-garden": "高尾駒木野庭園",
    "seiko-museum-ginza": "セイコーミュージアム 銀座",
    "fire-museum-tokyo": "消防博物館",
    "keio-rail-land": "京王れーるランド",
    "nhk-museum-of-broadcasting": "NHK放送博物館",
    "artizon-museum": "アーティゾン美術館",
    "mitsubishi-ichigokan-museum": "三菱一号館美術館",
    "mitsui-memorial-museum": "三井記念美術館",
    "machida-hanga-museum": "町田市立国際版画美術館",
    "ghibli-museum": "三鷹の森ジブリ美術館",
    "edogawa-natural-zoo": "江戸川区自然動物園",
    "adachi-park-of-living-things": "足立区生物園",
    "machida-squirrel-garden": "町田リス園",
    "kiyosumi-gardens": "清澄庭園",
    "kyu-shiba-rikyu-gardens": "旧芝離宮恩賜庭園",
    "kyu-furukawa-gardens": "旧古河庭園",
    "hamarikyu-gardens": "浜離宮恩賜庭園",
    "koishikawa-korakuen": "小石川後楽園",
    "tonogayato-garden": "殿ヶ谷戸庭園",
    "intermediatheque": "インターメディアテク",
    "tobacco-and-salt-museum": "たばこと塩の博物館",
    "tokyo-water-science-museum": "東京都水の科学館",
    "tokyo-metro-museum": "地下鉄博物館",
    "science-museum-tokyo": "科学技術館",
    "tamarokuto-science-center": "多摩六都科学館",
    "miraikan": "日本科学未来館",
    "national-archives-of-japan": "国立公文書館",
    "meteorological-science-museum": "気象科学館",
    "minato-science-museum": "みなと科学館",
    "itabashi-science-museum": "板橋区立教育科学館",
    "katsushika-museum": "葛飾区郷土と天文の博物館",
    "japanese-sword-museum": "刀剣博物館",
    "sumo-museum": "相撲博物館",
    "ancient-orient-museum": "古代オリエント博物館",
    "taito-calligraphy-museum": "書道博物館",
    "ota-memorial-museum": "太田記念美術館",
    "mingeikan": "日本民藝館",
    "fuchu-kyodonomori-museum": "府中市郷土の森博物館",
    "teien-art-museum": "東京都庭園美術館",
    "kasai-rinkai-aquarium": "葛西臨海水族園",
    "inokashira-park-zoo": "井の頭自然文化園",
    # 埼玉県
    "railway-museum-saitama": "鉄道博物館 (さいたま市)",
    "yaoko-kawagoe-art-museum": "ヤオコー川越美術館",
    "skip-city-visual-museum": "SKIPシティ",
    "saitama-environmental-science-center": "埼玉県環境科学国際センター",
    "kitamoto-nature-observation-park": "北本自然観察公園",
    "hanata-en-koshigaya": "花田苑",
    "mint-museum-saitama": "造幣局さいたま支局",
    "lotte-urawa-factory": "ロッテ浦和工場",
    "nakamuraya-chukaman-museum": "中華まんミュージアム",
    # 神奈川県
    "yokohama-port-museum": "横浜みなと博物館",
    "hakone-open-air-museum": "彫刻の森美術館",
    "moma-kamakura-hayama": "神奈川県立近代美術館",
    "yokohama-science-center": "はまぎん こども宇宙科学館",
    "enosui": "新江ノ島水族館",
    "sankeien-garden": "三溪園",
    "ofuna-botanical-garden": "神奈川県立大船フラワーセンター",
    "cupnoodles-museum-yokohama": "安藤百福発明記念館 横浜",
    "kirin-beer-yokohama-factory": "キリンビール横浜工場",
    "morinaga-morium": "森永エンゼルミュージアム MORIUM",
    "nissan-yokohama-plant": "日産自動車横浜工場",
    # 千葉県
    "rekihaku-national-museum": "国立歴史民俗博物館",
    "boso-no-mura": "千葉県立房総のむら",
    "sekiyado-castle-museum": "千葉県立関宿城博物館",
    "chiba-modern-science-industry": "千葉県立現代産業科学館",
    "museum-of-aeronautical-sciences": "航空科学博物館",
    "abiko-bird-museum": "我孫子市鳥の博物館",
    "mihama-en": "見浜園",
    "yatsu-rose-garden": "谷津バラ園",
    "yatsuhigata-nature-center": "谷津干潟自然観察センター",
    "kikkoman-soy-sauce-museum": "キッコーマンもの知りしょうゆ館",
    "glicopia-chiba": "グリコピア CHIBA",
    "megmilk-noda-factory": "雪印メグミルク野田工場",
    "yamasa-soy-sauce-factory": "ヤマサ醤油",
    "hachimitsu-koubou": "はちみつ工房",
    # 茨城県
    "ibaraki-nature-museum": "ミュージアムパーク茨城県自然博物館",
    "ibaraki-prefectural-museum-of-history": "茨城県立歴史館",
    "kodokan-mito": "弘道館",
    "yokaren-peace-memorial-museum": "予科練平和記念館",
    "museum-of-modern-art-ibaraki": "茨城県近代美術館",
    "kasama-nichido-museum-of-art": "笠間日動美術館",
    "ibaraki-ceramic-art-museum": "茨城県陶芸美術館",
    "tenshin-memorial-museum-of-art": "茨城県天心記念五浦美術館",
    "tsukuba-expo-center": "つくばエキスポセンター",
    "jaxa-tsukuba-space-center": "筑波宇宙センター",
    "geological-museum-tsukuba": "地質標本館",
    "aquaworld-oarai": "アクアワールド・大洗",
    "hitachi-kamine-zoo": "日立市かみね動物園",
    "kasumigaura-city-aquarium": "かすみがうら市水族館",
    "kairakuen-mito": "偕楽園",
    "hitachi-seaside-park": "国営ひたち海浜公園",
    "tsukuba-botanical-garden": "筑波実験植物園",
    "mentai-park-oarai": "めんたいパーク大洗",
    "asahi-super-dry-museum-ibaraki": "アサヒビール茨城工場",
    "meiji-naruhodo-factory-moriya": "明治守谷工場",
    # 栃木県
    "tochigi-prefectural-museum": "栃木県立博物館",
    "oya-history-museum": "大谷資料館",
    "ashikaga-gakko": "足利学校",
    "nikko-natural-science-museum": "栃木県立日光自然博物館",
    "tochigi-prefectural-museum-of-fine-arts": "栃木県立美術館",
    "utsunomiya-museum-of-art": "宇都宮美術館",
    "mashiko-museum-of-ceramic-art": "益子陶芸美術館",
    "bato-hiroshige-museum": "馬頭広重美術館",
    "tochigi-science-museum": "栃木県子ども総合科学館",
    "kuzu-fossil-museum": "葛生化石館",
    "mibumachi-toy-museum": "壬生町おもちゃ博物館",
    "nasu-animal-kingdom": "那須どうぶつ王国",
    "nakagawa-aquatic-park": "栃木県なかがわ水遊園",
    "utsunomiya-zoo": "宇都宮動物園",
    "ashikaga-flower-park": "あしかがフラワーパーク",
    "nikko-botanical-garden": "東京大学大学院理学系研究科附属植物園日光分園",
    "tochigi-flower-center": "とちぎ花センター",
    "honda-collection-hall": "ホンダコレクションホール",
    "new-ginger-museum": "岩下の新生姜ミュージアム",
    "bandai-museum-mibu": "バンダイミュージアム",
    # 群馬県
    "tomioka-silk-mill": "富岡製糸場",
    "gunma-museum-of-natural-history": "群馬県立自然史博物館",
    "gunma-prefectural-museum-of-history": "群馬県立歴史博物館",
    "usui-pass-railway-heritage-park": "碓氷峠鉄道文化むら",
    "museum-of-modern-art-gunma": "群馬県立近代美術館",
    "hara-museum-arc": "原美術館ARC",
    "arts-maebashi": "アーツ前橋",
    "gunma-museum-of-art-tatebayashi": "群馬県立館林美術館",
    "mukai-chiaki-science-museum": "向井千秋記念子ども科学館",
    "takasaki-youth-science-center": "高崎市少年科学館",
    "gunma-astronomical-observatory": "群馬県立ぐんま天文台",
    "gunma-safari-park": "群馬サファリパーク",
    "kiryugaoka-zoo": "桐生が岡動物園",
    "gunma-insect-world": "ぐんま昆虫の森",
    "akagi-nature-park": "赤城自然園",
    "nakanojo-gardens": "中之条ガーデンズ",
    "gunma-flower-park": "ぐんまフラワーパーク",
    "konnyaku-park": "こんにゃくパーク",
    "gateau-festa-harada-hq": "ガトーフェスタ・ハラダ",
    "subaru-visitor-center": "SUBARU矢島工場",
    # 関東フラワーパーク拡張（20施設）
    "hana-biyori": "HANA・BIYORI",
    "shikinokaori-rose-garden": "四季の香ローズガーデン",
    "shibuya-fureai-botanical-center": "渋谷区ふれあい植物センター",
    "yumenoshima-tropical-greenhouse": "夢の島熱帯植物館",
    "yono-park-rose-garden": "与野公園",
    "ina-rose-garden": "伊奈町制施行記念公園",
    "higashimatsuyama-botan-en": "東松山ぼたん園",
    "kana-garden": "神奈川県立花と緑のふれあいセンター 花菜ガーデン",
    "soleil-hill-yokosuka": "長井海の手公園 ソレイユの丘",
    "kurihama-flower-park": "くりはま花の国",
    "botanica-museum-inage": "千葉市花の美術館",
    "tokyo-german-village": "東京ドイツ村",
    "suigo-sawara-ayame-park": "水郷佐原あやめパーク",
    "ibaraki-flower-park": "いばらきフラワーパーク",
    "botanical-resort-rinne": "茨城県植物園",
    "mito-botanical-park": "水戸市植物公園",
    "nasu-flower-world": "那須フラワーワールド",
    "nikko-hanaichimonme": "日光花いちもんめ",
    "shikishima-park-rose-garden": "敷島公園ばら園",
    "tambara-lavender-park": "たんばらラベンダーパーク",
    # 関東イルミネーションパーク拡張（14施設）
    "yomiuriland": "よみうりランド",
    "tokyo-mega-illumi": "大井競馬場",
    "moominvalley-park": "ムーミンバレーパーク",
    "seibuen-amusement-park": "西武園ゆうえんち",
    "enoshima-samuel-cocking-garden": "江の島サムエル・コッキング苑",
    "sagamiko-mori-mori": "さがみ湖MORI MORI",
    "chiba-port-park": "千葉ポートパーク",
    "oyama-senmaida": "大山千枚田",
    "kawachi-fureai-park": "河内町",
    "kasumigaura-sogo-park": "霞ヶ浦総合公園",
    "grimm-no-mori": "グリムの森",
    "wakayama-farm-bamboo-forest": "若山農場",
    "mahoba-no-mori": "上野スカイブリッジ",
    "laran-fujioka": "道の駅ららん藤岡",
}

COMMONS_CATEGORY_OVERRIDES: dict[str, str] = {
    "tokyo-national-museum": "Tokyo National Museum",
    "edo-tokyo-museum": "Edo-Tokyo Museum",
    "edo-tokyo-open-air-architectural-museum": "Edo-Tokyo Open Air Architectural Museum",
    "boj-currency-museum": "Currency Museum, Institute for Monetary and Economic Studies, Bank of Japan",
    "kuroneko-yamato-museum": "Collections of Kuronekoyamato Museum",
    "higashimurayama-furusato-museum": "Higashimurayama Furusato Museum",
    "takao-komagino-garden": "Takao Komagino Garden",
    "shikinokaori-rose-garden": "Shikinokaori-rose-garden",
    "shibuya-fureai-botanical-center": "Shibuya Botanical Garden Fureai",
    "saitama-space-theater": "JACK Omiya",
    "yokohama-english-garden": "Yokohama English Garden",
    "nissan-yokohama-plant": "Nissan Engine Museum",
    "yatsuhigata-nature-center": "Yatsu Higata",
    "tochigi-flower-center": "Tochigi Flower Center",
    "intermediatheque": "Intermediatheque",
    "nmwa": "National Museum of Western Art, Tokyo",
    "national-museum-of-nature-and-science": "National Museum of Nature and Science, Tokyo",
    "ueno-zoo": "Ueno Zoo",
    "tama-zoological-park": "Tama Zoological Park",
    "kasai-rinkai-aquarium": "Tokyo Sea Life Park",
    "rikugien": "Rikugi-en",
    "shinjuku-gyoen": "Shinjuku Gyoen",
    "hamarikyu-gardens": "Hamarikyu Gardens",
    "koishikawa-korakuen": "Koishikawa Korakuen",
    "kyu-furukawa-gardens": "Kyu-Furukawa Gardens",
    "kyu-shiba-rikyu-gardens": "Kyu-Shiba-rikyu Garden",
    "kiyosumi-gardens": "Kiyosumi Garden",
    "mukojima-hyakkaen": "Mukojima-Hyakkaen Gardens",
    "tonogayato-garden": "Tonogayato Garden",
    "teien-art-museum": "Tokyo Metropolitan Teien Art Museum",
    "tokyo-metro-museum": "Tokyo Metro Museum",
    "suntory-musashino-brewery": "Suntory Brewery Musashino Factory",
    "jal-sky-museum": "JAL Sky Museum",
    "ana-blue-hangar-tour": "ANA Blue Hangar Tour",
    "tamarokuto-science-center": "Tamarokuto Science Center",
    "miraikan": "Miraikan",
    "showa-kinen-park": "Showa Memorial Park",
    "postal-museum-japan": "Postal Museum Japan",
    "ishikawa-brewery-tour": "Ishikawa Brewery",
    "seiko-museum-ginza": "The Seiko Museum",
    "polar-science-museum": "Polar Science Museum",
    # 埼玉県
    "railway-museum-saitama": "Railway Museum (Saitama)",
    "saitama-prefectural-museum-history-folklore": "Saitama Prefectural Museum of History and Folklore",
    "momas-saitama": "The Museum of Modern Art, Saitama",
    "omiya-bonsai-art-museum": "Omiya Bonsai Art Museum",
    "kadokawa-musashino-museum": "Kadokawa Culture Museum",
    "kawagoe-city-museum": "Kawagoe City Museum",
    "kawagoe-art-museum": "Kawagoe City Art Museum",
    "saitama-childrens-zoo": "Saitama Children's Zoo",
    "tobu-zoo": "Tobu Zoo",
    "musashi-kyuryo-forest-park": "Musashi-Kyuryo National Government Park",
    # 神奈川県
    "kanagawa-prefectural-museum-history": "Kanagawa Prefectural Museum of Cultural History",
    "kanagawa-museum-natural-history": "Kanagawa Prefectural Museum of Natural History",
    "yokohama-port-museum": "Yokohama Port Museum",
    "kawasaki-nihon-minkaen": "Nihon Minka-en",
    "yokohama-museum-of-art": "Yokohama Museum of Art",
    "pola-museum-of-art": "Pola Museum of Art",
    "hakone-open-air-museum": "Hakone Open-Air Museum",
    "moma-kamakura-hayama": "Museum of Modern Art, Kamakura & Hayama (Hayama)",
    "yokosuka-museum-of-art": "Yokosuka Museum of Art",
    "fujiko-f-fujio-museum": "Fujiko･F･Fujio Museum",
    "zoorasia": "Zoorasia",
    "nogeyama-zoo": "Nogeyama Zoo",
    "kanazawa-zoo": "Kanazawa Zoo",
    "enosui": "Enoshima Aquarium",
    "hakkeijima-sea-paradise": "Yokohama Hakkeijima Sea Paradise",
    "sankeien-garden": "Sankeien",
    "hakone-gora-park": "Hakone Gora Park",
    "cupnoodles-museum-yokohama": "Cupnoodles Museum Yokohama",
    "kirin-beer-yokohama-factory": "Kirin Beer Yokohama Plant",
    # 千葉県
    "rekihaku-national-museum": "National Museum of Japanese History",
    "chiba-prefectural-central-museum": "Natural History Museum and Institute, Chiba",
    "boso-no-mura": "Boso-no-Mura",
    "sekiyado-castle-museum": "Sekiyado Castle",
    "chiba-prefectural-museum-of-art": "Chiba Prefectural Museum of Art",
    "chiba-city-museum-of-art": "Chiba City Museum of Art",
    "ichihara-lakeside-museum": "Ichihara Lakeside Museum",
    "ichikawa-higashiyama-kaii-museum": "Kaii Higashiyama Memorial Museum",
    "chiba-city-museum-of-science": "Qiball",
    "museum-of-aeronautical-sciences": "Museum of Aeronautical Sciences",
    "chiba-zoological-park": "Chiba Zoological Park",
    "kamogawa-seaworld": "Kamogawa Sea World",
    "ichikawa-zoo": "Ichikawa City Zoo",
    "mother-farm": "Mother Farm",
    "funabashi-andersen-park": "Funabashi Andersen Park",
    "keisei-rose-garden": "Keisei Rose Garden",
    "mihama-en": "Mihama-en",
    # 茨城県・栃木県・群馬県
    "ibaraki-nature-museum": "Ibaraki Nature Museum",
    "kodokan-mito": "Kodokan (Mito)",
    "yokaren-peace-memorial-museum": "Yokaren Peace Memorial Museum",
    "museum-of-modern-art-ibaraki": "Museum of Modern Art, Ibaraki",
    "kasama-nichido-museum-of-art": "Kasama Nichido Museum of Art",
    "ibaraki-ceramic-art-museum": "Ibaraki Ceramic Art Museum",
    "tenshin-memorial-museum-of-art": "Tenshin Memorial Museum of Art, Ibaraki",
    "tsukuba-expo-center": "Tsukuba Expo Center",
    "jaxa-tsukuba-space-center": "Tsukuba Space Center",
    "geological-museum-tsukuba": "Geological Museum Tsukuba",
    "aquaworld-oarai": "Aqua World Ibaraki Prefecture Oarai Aquarium",
    "hitachi-kamine-zoo": "Kamine Zoo",
    "kairakuen-mito": "Kairaku-en",
    "hitachi-seaside-park": "Hitachi Seaside Park",
    "tsukuba-botanical-garden": "Tsukuba Botanical Garden",
    "tochigi-prefectural-museum": "Tochigi Prefectural Museum",
    "oya-history-museum": "Oya History Museum",
    "ashikaga-gakko": "Ashikaga Gakko",
    "nikko-natural-science-museum": "Tochigi Prefectural Nikko Natural Science Museum",
    "tochigi-prefectural-museum-of-fine-arts": "Tochigi Prefectural Museum of Fine Arts",
    "utsunomiya-museum-of-art": "Utsunomiya Museum of Art",
    "mashiko-museum-of-ceramic-art": "Mashiko Museum of Ceramic Art",
    "bato-hiroshige-museum": "Nakagawa-machi Bato Hiroshige Museum of Art",
    "nasu-animal-kingdom": "Nasu Animal Kingdom",
    "nakagawa-aquatic-park": "Nakagawa Aquatic Park",
    "utsunomiya-zoo": "Utsunomiya Zoo",
    "ashikaga-flower-park": "Ashikaga Flower Park",
    "nikko-botanical-garden": "Nikko Botanical Garden",
    "honda-collection-hall": "Honda Collection Hall",
    "tomioka-silk-mill": "Tomioka Silk Mill",
    "gunma-museum-of-natural-history": "Gunma Museum of Natural History",
    "gunma-prefectural-museum-of-history": "Gunma Prefectural Museum of History",
    "usui-pass-railway-heritage-park": "Usui Pass Railway Heritage Park",
    "museum-of-modern-art-gunma": "Museum of Modern Art, Gunma",
    "hara-museum-arc": "Hara Museum ARC",
    "arts-maebashi": "Arts Maebashi",
    "gunma-museum-of-art-tatebayashi": "Gunma Museum of Art, Tatebayashi",
    "mukai-chiaki-science-museum": "Mukai Chiaki Children's Science Museum",
    "gunma-astronomical-observatory": "Gunma Astronomical Observatory",
    "gunma-safari-park": "Gunma Safari Park",
    "kiryugaoka-zoo": "Kiryugaoka Amusement Park and Zoo",
    "gunma-insect-world": "Gunma Insect World",
    "gunma-flower-park": "Gunma Flower Park",
    "akagi-nature-park": "Akagi Nature Park",
    # 関東イルミネーションパーク拡張
    "yomiuriland": "Yomiuriland",
    "tokyo-mega-illumi": "Oi Racecourse",
    "seibuen-amusement-park": "Seibuen Amusement Park",
    "enoshima-samuel-cocking-garden": "Enoshima Samuel Cocking Garden",
    "chiba-port-park": "Chiba Port Park",
    "oyama-senmaida": "Oyama Senmaida",
}

# Commons上で検索語を明示したい施設
COMMONS_SEARCH_OVERRIDES: dict[str, str] = {
    "taito-shitamachi-museum": "Shitamachi Museum Ueno",
    "boj-currency-museum": "Currency Museum Bank of Japan",
    "intermediatheque": "Intermediatheque",
    "postal-museum-japan": "Postal Museum Japan",
    "ishikawa-brewery-tour": "石川酒造",
    "seiko-museum-ginza": "Seiko Museum",
    "suntory-musashino-brewery": "Suntory Musashino Brewery",
    "jal-sky-museum": "JAL Sky Museum Haneda",
    "ana-blue-hangar-tour": "ANA Blue Hangar",
    "kewpie-mayo-terrace": "マヨテラス",
    "kuroneko-yamato-museum": "クロネコヤマトミュージアム",
    "gas-science-center": "Gas Science Center Toyosu",
    "planetaria-tokyo": "プラネタリアTOKYO",
    "cosmo-planetarium-shibuya": "Cosmo Planetarium Shibuya",
    "minato-science-museum": "みなと科学館",
    "meteorological-science-museum": "Meteorological Science Museum Tokyo",
    "adachi-park-of-living-things": "Adachi Park of Living Things",
    "machida-squirrel-garden": "Machida Squirrel Garden",
    "takao-komagino-garden": "高尾駒木野庭園",
    "kodaira-suzuki-site-museum": "鈴木遺跡",
    "higashimurayama-furusato-museum": "東村山ふるさと歴史館",
    "keio-rail-land": "Keio Rail-Land",
    "tokyo-water-science-museum": "東京都水の科学館",
    # 埼玉県・神奈川県・千葉県
    "railway-museum-saitama": "Railway Museum Saitama",
    "saitama-sakitama-museum": "Sakitama Museum",
    "saitama-museum-natural-history": "Saitama Museum of Natural History",
    "saitama-river-museum": "Saitama Museum of Rivers",
    "urawa-art-museum": "Urawa Art Museum",
    "yaoko-kawagoe-art-museum": "Yaoko Kawagoe Art Museum",
    "kawaguchi-science-museum": "Kawaguchi Science Museum",
    "saitama-space-theater": "さいたま市宇宙劇場",
    "saitama-aquarium": "Saitama Aquarium Hanyu",
    "omiya-park-small-zoo": "Omiya Park Zoo",
    "kawaguchi-green-center": "Kawaguchi Green Center",
    "mint-museum-saitama": "造幣さいたま博物館",
    "glicopia-east": "Glicopia East",
    "lotte-urawa-factory": "ロッテ浦和工場",
    "yokohama-history-museum": "Yokohama History Museum",
    "kamakura-museum-history-culture": "Kamakura Museum of History and Culture",
    "yokohama-science-center": "Yokohama Science Center",
    "mitsubishi-minatomirai-industrial-museum": "Mitsubishi Minatomirai Industrial Museum",
    "sagamihara-city-museum": "Sagamihara City Museum",
    "kawasaki-science-museum": "かわさき宙と緑の科学館",
    "yokohama-english-garden": "Yokohama English Garden",
    "ofuna-botanical-garden": "Ofuna Botanical Garden",
    "odawara-flower-garden": "Odawara Flower Garden",
    "morinaga-morium": "MORIUM",
    "nissan-yokohama-plant": "Nissan Yokohama Plant Engine Museum",
    "inoh-tadataka-museum": "Inoh Tadataka Museum",
    "urayasu-folk-museum": "Urayasu City Folk Museum",
    "sakura-city-museum-of-art": "Sakura City Museum of Art",
    "naritasan-calligraphy-museum": "Naritasan Museum of Calligraphy",
    "chiba-modern-science-industry": "Chiba Museum of Science and Industry",
    "abiko-bird-museum": "Abiko City Museum of Birds",
    "yatsu-rose-garden": "Yatsu Rose Garden",
    "yatsuhigata-nature-center": "Yatsuhigata",
    "kikkoman-soy-sauce-museum": "Kikkoman Soy Sauce Museum",
    "glicopia-chiba": "Glicopia Chiba",
    "yamasa-soy-sauce-factory": "Yamasa Choshi",
    # 茨城県・栃木県・群馬県
    "ibaraki-prefectural-museum-of-history": "Ibaraki Prefectural Museum of History",
    "kasumigaura-city-aquarium": "Kasumigaura Aquarium",
    "mentai-park-oarai": "Mentai Park Oarai",
    "asahi-super-dry-museum-ibaraki": "Asahi Breweries Ibaraki",
    "meiji-naruhodo-factory-moriya": "Meiji Moriya factory",
    "tochigi-science-museum": "Tochigi Science Museum",
    "kuzu-fossil-museum": "Kuzu Fossil Museum",
    "mibumachi-toy-museum": "Mibumachi Toy Museum",
    "tochigi-flower-center": "Tochigi Flower Center",
    "new-ginger-museum": "Iwashita New Ginger Museum",
    "bandai-museum-mibu": "Bandai Museum Mibu",
    "takasaki-youth-science-center": "Takasaki Youth Science Center",
    "akagi-nature-park": "赤城自然園",
    "nakanojo-gardens": "Nakanojo Gardens",
    "konnyaku-park": "Konnyaku Park",
    "gateau-festa-harada-hq": "Gateau Festa Harada",
    "subaru-visitor-center": "Subaru Yajima Plant",
    # 関東フラワーパーク拡張（20施設）
    "hana-biyori": "HANA BIYORI Yomiuriland",
    "shikinokaori-rose-garden": "Shikinokaori Rose Garden",
    "shibuya-fureai-botanical-center": "Shibuya Botanical Garden",
    "yumenoshima-tropical-greenhouse": "Yumenoshima Tropical Greenhouse Dome",
    "yono-park-rose-garden": "Yono Park",
    "ina-rose-garden": "Ina Town Park Rose Garden",
    "higashimatsuyama-botan-en": "Higashimatsuyama Botan-en",
    "kana-garden": "Kana Garden Hiratsuka",
    "soleil-hill-yokosuka": "Soleil Hill Yokosuka",
    "kurihama-flower-park": "Kurihama Flower Park",
    "botanica-museum-inage": "Chiba City Floral Museum",
    "tokyo-german-village": "Tokyo German Village",
    "suigo-sawara-ayame-park": "Suigo Sawara Aquatic Botanical Garden",
    "ibaraki-flower-park": "Ibaraki Flower Park",
    "botanical-resort-rinne": "Ibaraki Botanical Garden Naka",
    "mito-botanical-park": "Mito Municipal Botanical Park",
    "nasu-flower-world": "Nasu Flower World",
    "nikko-hanaichimonme": "Nikko Hanaichimonme",
    "shikishima-park-rose-garden": "Shikishima Park Rose Garden Maebashi",
    "tambara-lavender-park": "Tambara Lavender Park",
}

# 手動で分かっている除外ファイル（関連性が低い近隣建物等）
EXACT_REJECT_TITLES = {
    "File:Bunkyo Civic Center (11168023505).jpg",
    "File:上野公園ビル.jpg",
    "File:火災報知機発信機 能美防災 (24621481609).jpg",
    "File:Tokyo National Museum logo.svg",
    "File:Ryōgoku Station-1.jpg",
    "File:National Institute of Japanese Literature.jpg",
    "File:Euro coins and banknotes.jpg",
    "File:Kodaira City Hall.jpg",
    "File:Tokyo Science Pavilion.jpg",
    "File:170312 Ginza Tokyo Japan01s3.jpg",
    "File:JardimBotanicoCuritiba.plantasdecuritiba.JPG",
}

# Wikimedia Commons 上で個別ファイル名が確定している権利確認済み写真
EXACT_INCLUDE_TITLES: dict[str, list[str]] = {
    "boj-currency-museum": ["File:Currency Museum of the Bank of Japan.jpg"],
    "minato-science-museum": [
        "File:Cardboard make steam locomotives in Minato Science Museum 01.jpg",
        "File:Cardboard make steam locomotives in Minato Science Museum 02.jpg",
    ],
    "planetaria-tokyo": [
        "File:Yurakucho Marion 2024.jpg",
        "File:Yurakucho Center Building 20150915.JPG",
        "File:Yurakucho Marion 2.jpg",
        "File:Yurakucho Marion.jpg",
        "File:Seiko Mullion Clock.jpg",
    ],
    "shibuya-fureai-botanical-center": [
        "File:Workshop floor at Shibuya City Botanical Garden FUREAI.jpg",
        "File:Shibuya City Botanical Garden FUREAI, after 2023 renewal.jpg",
    ],
    "kitamoto-nature-observation-park": [
        "File:Kitamoto Kitamoto-Nature-Park Edohigan 1.JPG",
    ],
    "kirin-beer-yokohama-factory": [
        "File:Kirin beer yokohama factory kanagawa 2009.JPG",
    ],
    "nissan-yokohama-plant": [
        "File:NissanGuesthall.jpg",
    ],
    "yatsuhigata-nature-center": [
        "File:谷津干潟自然観察センター20240608-P1043127.jpg",
        "File:谷津干潟（谷津干潟自然観察センター）20240608-P1043137.jpg",
        "File:谷津干潟（谷津干潟自然観察センター）20240608-P1043144.jpg",
    ],
    "ibaraki-ceramic-art-museum": [
        "File:Ibaraki Ceramic Art Museum.JPG",
    ],
    "mentai-park-oarai": [
        "File:Kanefuku Mentai Park.JPG",
    ],
    "asahi-super-dry-museum-ibaraki": [
        "File:Asahi Breweries Ltd Ibaraki Brewerie.jpg",
    ],
    "saitama-space-theater": [
        "File:JACK Omiya 20150211.jpg",
        "File:JACK Ohmiya.JPG",
        "File:Jack Omiya.jpg",
    ],
    "shikinokaori-rose-garden": [
        "File:色彩のローズガーデン(ブロッチ・ガーデン).jpg",
        "File:香りのローズガーデン.jpg",
    ],
    "yokohama-english-garden": [
        "File:Arch - Flickr - ai3310X.jpg",
        "File:English Garden roses (39081056484).jpg",
        "File:English Garden roses (39791059151).jpg",
        "File:English Garden roses (39791068601).jpg",
    ],
    "suntory-musashino-brewery": [
        "File:Suntory.musashino.beer.brewery.fuchu.tokyo 01.jpg",
        "File:Suntory.musashino.beer.fuchu.jpg",
        "File:FuchuTokyoJapan011.jpg",
    ],
    "kodaira-suzuki-site-museum": [
        "File:Suzuki Remains Museum.JPG",
    ],
    "morinaga-morium": [
        "File:Morinaga Tsurumi Factory -01.jpg",
    ],
    "kewpie-mayo-terrace": [
        "File:Sengawa Kewport 1.jpg",
        "File:キユーピー仙川工場.JPG",
        "File:Kewpie clocks at Sengawa.jpg",
        "File:Sengawa kewpie (48393276671).jpg",
    ],
    "kikkoman-soy-sauce-museum": [
        "File:Kikkoman monoshiri syouyukan 2024.jpg",
        "File:Kikkoman Noda Goyogura.jpg",
        "File:Kikkoman Noda 01.jpg",
        "File:Kikkoman Noda 02.jpg",
        "File:KIKKOMAN Corporation head office.jpg",
    ],
    "yamasa-soy-sauce-factory": [
        "File:Yamasa Corporation Choshi Plant 1 in Kitaogawacho, Choshi, Chiba - Jul 8, 2023.jpg",
        "File:Yamasa Corporation head office 01.jpg",
        "File:Yamasa Corporation head office.JPG",
    ],
    "mihama-en": [
        "File:Mihamaen.jpg",
        "File:Mihama-en, Makuhari Seaside Park, Chiba - Jul 11, 2008 (1).jpg",
    ],
    "bato-hiroshige-museum": [
        "File:Bato Hiroshige Museum of Art 20260315.jpg",
        "File:Bato Hiroshige Museum 2009.jpg",
        "File:Briefly Abridged Calendar of 1873, Hiroshige Museum of Art.JPG",
        "File:Calendar for 1907, Nakai Tokujiro (Pub.), Hiroshige Museum of Art.JPG",
        "File:Daisho for 1789, Hiroshige Museum of Art.JPG",
        "File:Daishō by Utagawa Kuniyasu, 1828, Hiroshige Museum of Art.JPG",
    ],
    "kiryugaoka-zoo": [
        "File:桐生が岡動物園 - panoramio.jpg",
        "File:桐生が岡動物園のペンギン - panoramio.jpg",
        "File:Zoo monkey.jpg",
        "File:桐生が岡動物園猿山のサル - panoramio.jpg",
        "File:桐生が岡動物園入り口売店 - panoramio (1).jpg",
        "File:桐生が岡動物園入り口売店 - panoramio (2).jpg",
    ],
    "shikishima-park-rose-garden": [
        "File:敷島バラ園 - panoramio - u-ra.jpg",
        "File:敷島バラ園 - panoramio.jpg",
        "File:バラ園 - panoramio.jpg",
        "File:前橋敷島公園 - panoramio.jpg",
    ],
    "tokyo-mega-illumi": [
        "File:大井競馬場のイルミネーション「journey-illumination～光の世界を旅する～」と「スタークルージング」（2015年12月31日）.JPG",
    ],
    "yomiuriland": [
        "File:Yomiuriland-20100411.jpg",
        "File:Yomiuriland Sky shuttle 2021-11-25 01.jpg",
        "File:Yomiuriland Sky shuttle 2021-11-25 02.jpg",
        "File:Yomiuriland Sky shuttle 2021-11-25 03.jpg",
    ],
    "moominvalley-park": [
        "File:Moominvalley Park 2019a.jpg",
        "File:Moominvalley Park 2019b.jpg",
        "File:Moominvalley Park 2019c.jpg",
        "File:Moominvalley Park 2019d.jpg",
        "File:Moominvalley Park 2019e.jpg",
    ],
    "mahoba-no-mori": [
        "File:Ueno-skybridge zenkei.JPG",
        "File:Ueno Skybridge2.jpg",
        "File:Ueno Skybridge1.jpg",
        "File:Ueno Skybridge3.jpg",
    ],
    "laran-fujioka": [
        "File:Michinoeki fujioka.jpg",
    ],
}

# Wikipedia側画像や広域Commonsカテゴリの誤混入を防ぎ、EXACT_INCLUDE_TITLESのみを採用する施設
EXACT_ONLY_IDS: set[str] = {
    "suntory-musashino-brewery",
    "kodaira-suzuki-site-museum",
    "morinaga-morium",
    "kewpie-mayo-terrace",
    "kikkoman-soy-sauce-museum",
    "yamasa-soy-sauce-factory",
    "mihama-en",
    "bato-hiroshige-museum",
    "kiryugaoka-zoo",
    "shikishima-park-rose-garden",
    "moominvalley-park",
    "mahoba-no-mori",
    "laran-fujioka",
    "kawachi-fureai-park",
    "yomiuriland",
}

# ja.wikipedia のあいまい検索で自治体・汎用記事の画像を誤混入しやすい施設
SKIP_WIKI_CURATED_IDS: set[str] = {
    "boj-currency-museum",
    "minato-science-museum",
    "saitama-space-theater",
    "yatsuhigata-nature-center",
    "ibaraki-ceramic-art-museum",
    "nissan-yokohama-plant",
    "kodaira-suzuki-site-museum",
    "morinaga-morium",
    "kikkoman-soy-sauce-museum",
    "yamasa-soy-sauce-factory",
    "suntory-musashino-brewery",
    "kewpie-mayo-terrace",
    "fujiko-f-fujio-museum",
    "mihama-en",
    "bato-hiroshige-museum",
    "kiryugaoka-zoo",
    "nikko-botanical-garden",
    "moominvalley-park",
    "mahoba-no-mori",
    "laran-fujioka",
    "kawachi-fureai-park",
    "kasumigaura-sogo-park",
    "grimm-no-mori",
    "wakayama-farm-bamboo-forest",
    "sagamiko-mori-mori",
    "yomiuriland",
}

# 複合施設入居館など、外観写真のキャプションを正確に明記したい場合の固定キャプション
EXACT_CAPTION_OVERRIDES: dict[str, str] = {
    "planetaria-tokyo": "コニカミノルタプラネタリアTOKYOが入る有楽町マリオンの外観",
    "saitama-space-theater": "さいたま市宇宙劇場が入るJACK大宮の外観",
    "morinaga-morium": "森永エンゼルミュージアム MORIUMが併設される森永製菓鶴見工場の外観",
}

ASPECT_ORDER = [
    "外観・建築",
    "館内・展示空間",
    "展示・見どころ",
    "庭園・周辺・季節",
    "体験・設備・案内",
    "図版・配置図",
]


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    s = html.unescape(str(raw))
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm(s: str) -> str:
    return re.sub(r"[\s・･,，.。()（）「」『』〈〉\-_:/]", "", unicodedata.normalize("NFKC", s or "").lower())


def fetch_json(url: str, retries: int = 4) -> dict | None:
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504):
                ra = e.headers.get("Retry-After")
                wait = int(ra) if ra and ra.isdigit() else min(20, 2 * (attempt + 1))
                time.sleep(wait)
                continue
            return None
        except Exception:
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None
    return None


def commons_api(params: dict[str, str | int]) -> dict | None:
    base = {"format": "json", "origin": "*"}
    base.update({k: str(v) for k, v in params.items()})
    return fetch_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(base))


def ja_wiki_api(params: dict[str, str | int]) -> dict | None:
    base = {"format": "json"}
    base.update({k: str(v) for k, v in params.items()})
    return fetch_json("https://ja.wikipedia.org/w/api.php?" + urllib.parse.urlencode(base))


def normalize_wikimedia_thumb(url: str) -> str:
    if not url:
        return ""
    u = url.split("?")[0]
    u = re.sub(r"^https://thumb\.wikimedia\.org/", "https://upload.wikimedia.org/", u)
    return u


def resolve_wiki_and_wikidata(fid: str, name: str) -> tuple[str | None, str | None, list[str]]:
    """(qid, commons_category, curated_file_titles) を返す。"""
    title_candidates = []
    if fid in WIKIPEDIA_TITLE_OVERRIDES:
        title_candidates.append(WIKIPEDIA_TITLE_OVERRIDES[fid])
    if name not in title_candidates:
        title_candidates.append(name)

    qid = None
    curated_files: list[str] = []
    found_title = None

    for title in title_candidates:
        d = ja_wiki_api({
            "action": "query",
            "titles": title,
            "redirects": 1,
            "prop": "pageprops|images",
            "imlimit": 40,
        })
        if not d:
            continue
        pages = d.get("query", {}).get("pages", {})
        for pid, p in pages.items():
            if int(pid) > 0:
                found_title = p.get("title")
                qid = p.get("pageprops", {}).get("wikibase_item")
                for im in p.get("images", []):
                    t = im.get("title", "")
                    if t.startswith(("ファイル:", "File:")):
                        curated_files.append("File:" + t.split(":", 1)[1])
                break
        if found_title:
            break

    if not found_title:
        d = ja_wiki_api({"action": "query", "list": "search", "srsearch": name, "srlimit": 3})
        if d:
            n_name = norm(name)
            for hit in d.get("query", {}).get("search", []):
                ht = hit.get("title", "")
                n_ht = norm(ht)
                if n_ht and (n_ht in n_name or n_name in n_ht):
                    d2 = ja_wiki_api({
                        "action": "query",
                        "titles": ht,
                        "redirects": 1,
                        "prop": "pageprops|images",
                        "imlimit": 30,
                    })
                    if d2:
                        for pid, p in d2.get("query", {}).get("pages", {}).items():
                            if int(pid) > 0:
                                qid = p.get("pageprops", {}).get("wikibase_item")
                                for im in p.get("images", []):
                                    t = im.get("title", "")
                                    if t.startswith(("ファイル:", "File:")):
                                        curated_files.append("File:" + t.split(":", 1)[1])
                                break
                    break

    commons_cat = COMMONS_CATEGORY_OVERRIDES.get(fid)
    if qid:
        wd = fetch_json(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
        if wd:
            claims = wd.get("entities", {}).get(qid, {}).get("claims", {})
            p18_vals = [
                c["mainsnak"]["datavalue"]["value"]
                for c in claims.get("P18", [])
                if "datavalue" in c.get("mainsnak", {})
            ]
            for fn in reversed(p18_vals):
                ft = "File:" + fn.replace("_", " ")
                if ft in curated_files:
                    curated_files.remove(ft)
                curated_files.insert(0, ft)
            if not commons_cat:
                p373_vals = [
                    c["mainsnak"]["datavalue"]["value"]
                    for c in claims.get("P373", [])
                    if "datavalue" in c.get("mainsnak", {})
                ]
                for cv in p373_vals:
                    if cv not in GENERIC_BAD_CATEGORIES:
                        commons_cat = cv
                        break

    return qid, commons_cat, curated_files


def fetch_category_candidates(cat_name: str, max_direct: int = 30, max_subcats: int = 6) -> list[str]:
    titles: list[str] = []
    d = commons_api({
        "action": "query",
        "list": "categorymembers",
        "cmtitle": f"Category:{cat_name}",
        "cmtype": "subcat|file",
        "cmlimit": 60,
    })
    if not d:
        return titles
    subcats: list[str] = []
    for m in d.get("query", {}).get("categorymembers", []):
        if m.get("ns") == 6:
            titles.append(m["title"])
        elif m.get("ns") == 14:
            st = m["title"].replace("Category:", "")
            if not SKIP_SUBCAT_RE.search(st):
                subcats.append(st)

    # 良さそうなサブカテゴリを優先（外観・内部・展示・庭園・動物・夜景等）
    subcats.sort(key=lambda s: (0 if GOOD_SUBCAT_RE.search(s) else 1, s))
    selected_subcats = subcats[:max_subcats]
    titles = titles[:max_direct]

    for sc in selected_subcats:
        d2 = commons_api({
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:{sc}",
            "cmtype": "file",
            "cmlimit": 15,
        })
        if not d2:
            continue
        for m in d2.get("query", {}).get("categorymembers", []):
            if m.get("ns") == 6 and m["title"] not in titles:
                titles.append(m["title"])
        time.sleep(0.15)
    return titles


def fetch_search_candidates(query: str, limit: int = 12) -> list[str]:
    d = commons_api({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": 6,
        "srlimit": limit,
    })
    if not d:
        return []
    return [h["title"] for h in d.get("query", {}).get("search", []) if h.get("title", "").startswith("File:")]


def fetch_imageinfo_batch(titles: list[str], thumb_width: int = 500) -> dict[str, dict]:
    out: dict[str, dict] = {}
    unique = list(dict.fromkeys(titles))
    for i in range(0, len(unique), 35):
        chunk = unique[i:i + 35]
        d = commons_api({
            "action": "query",
            "titles": "|".join(chunk),
            "prop": "imageinfo",
            "iiprop": "url|mime|size|extmetadata",
            "iiurlwidth": thumb_width,
        })
        if not d:
            continue
        for pid, p in d.get("query", {}).get("pages", {}).items():
            if int(pid) < 0:
                continue
            ii_list = p.get("imageinfo")
            if ii_list:
                out[p["title"]] = ii_list[0]
        time.sleep(0.15)
    return out


def fetch_display_urls(titles: list[str], width: int = 1280) -> dict[str, str]:
    out: dict[str, str] = {}
    for i in range(0, len(titles), 35):
        chunk = titles[i:i + 35]
        d = commons_api({
            "action": "query",
            "titles": "|".join(chunk),
            "prop": "imageinfo",
            "iiprop": "url|size",
            "iiurlwidth": width,
        })
        if not d:
            continue
        for pid, p in d.get("query", {}).get("pages", {}).items():
            if int(pid) < 0:
                continue
            ii = (p.get("imageinfo") or [None])[0]
            if not ii:
                continue
            tu = normalize_wikimedia_thumb(ii.get("thumburl") or "")
            raw = normalize_wikimedia_thumb(ii.get("url") or "")
            w = ii.get("width", 0)
            out[p["title"]] = tu if (tu and w > width) else raw
    return out


def classify_aspect(category_jp: str, title: str, desc: str, cats: str) -> str:
    text = f"{title} {desc} {cats}".lower()
    if re.search(r"(?:floor[ _-]?plan|site[ _-]?map|layout|map of|館内図|配置図|見取図)", text):
        return "図版・配置図"
    if re.search(
        r"(?:interior|inside|gallery|exhibition|hall\b|corridor|atrium|lobby|stair|ceiling|room|"
        r"展示室|館内|内部|吹き抜け|エントランス|ロビー|天井|廊下|室内|フロア)",
        text,
    ):
        return "館内・展示空間"
    if re.search(
        r"(?:garden|pond|cherry|sakura|autumn|maple|foliage|flower|plum|iris|azalea|lotus|rose|"
        r"courtyard|bamboo|bridge|teahouse|lawn|forest|park|season|spring|summer|winter|night|illuminat|"
        r"庭園|池|桜|紅葉|梅|花|菖蒲|つつじ|茶屋|橋|中庭|夜景|ライトアップ|四季|芝生|散策|森)",
        text,
    ):
        return "庭園・周辺・季節"
    if re.search(
        r"(?:workshop|experience|hands-on|simulator|planetarium|projector|theater|cafe|restaurant|shop|"
        r"entrance|ticket|reception|tasting|brewery|tank|bottling|line|factory|hangar|cockpit|"
        r"体験|試飲|試食|プラネタリウム|投影|シミュレータ|カフェ|ショップ|工場|タンク|製造|格納庫)",
        text,
    ):
        return "体験・設備・案内"
    if re.search(
        r"(?:exterior|facade|building|main[ _]gate|front[ _]view|architecture|honkan|shinkan|"
        r"外観|正面|正門|本館|新館|建物|建築|入口|全景|表門|門)",
        text,
    ):
        return "外観・建築"
    if category_jp == "庭園・植物園・自然観察園":
        return "庭園・周辺・季節"
    if category_jp in ("動物園・水族館", "博物館・歴史・民俗", "美術館・工芸・書道・写真", "科学館・プラネタリウム"):
        return "展示・見どころ"
    return "外観・建築"


def build_japanese_caption(facility_name: str, aspect: str, title: str, desc_raw: str) -> str:
    desc = strip_html(desc_raw)
    # 日本語をある程度含み短く自然な説明文があれば補助的に使う
    if desc:
        jp_chars = len(re.findall(r"[ぁ-んァ-ヶ一-龯]", desc))
        if jp_chars >= 4 and len(desc) <= 80 and not re.search(r"https?://|wikimedia|commons", desc, re.I):
            cleaned = desc.strip(" 。.、")
            if facility_name not in cleaned:
                return f"{facility_name}（{aspect}）：{cleaned}"
            return f"{cleaned}（{aspect}）"
    # ファイル名に日本語の説明があれば参考にする（極端に長いものは省く）
    stem = re.sub(r"^File:", "", title)
    stem = re.sub(r"\.[a-zA-Z0-9]+$", "", stem).replace("_", " ").strip()
    if len(re.findall(r"[ぁ-んァ-ヶ一-龯]", stem)) >= 4 and len(stem) <= 45:
        stem = re.sub(r"\s*\([^)]*\d{4}[^)]*\)\s*", "", stem)
        stem = re.sub(r"\s*\d{6,}\s*", "", stem).strip()
        if stem and stem != facility_name and not re.search(r"\b(IMG|DSC|DSCF|PXL)\b", stem, re.I):
            return f"{facility_name}（{aspect}）：{stem}"
    return f"{facility_name}（{aspect}）"


def is_relevant_candidate(
    fid: str,
    name: str,
    title: str,
    desc: str,
    cats: str,
    commons_cat: str | None,
    from_curated: bool,
    from_category: bool,
) -> bool:
    if title in EXACT_REJECT_TITLES:
        return False
    rej = FACILITY_REJECT_RE.get(fid)
    if rej and rej.search(f"{title} {desc}"):
        return False
    if NOISE_FILE_RE.search(title):
        return False
    if NOISE_FILE_RE.search(cats):
        # 少し緩く: カテゴリ名にロゴ/肖像等が含まれていてもタイトルが本館外観なら除外しない
        if re.search(r"(?:logo|coat of arms|portrait|fire alarm|manhole|stamp|ticket|poster)", title, re.I):
            return False
    if from_curated or from_category:
        return True
    hay = norm(f"{title} {desc} {cats}")
    tokens = [norm(name)]
    if fid in WIKIPEDIA_TITLE_OVERRIDES:
        tokens.append(norm(WIKIPEDIA_TITLE_OVERRIDES[fid]))
    if commons_cat:
        tokens.append(norm(commons_cat))
    if fid in COMMONS_SEARCH_OVERRIDES:
        tokens.append(norm(COMMONS_SEARCH_OVERRIDES[fid]))
    for t in tokens:
        if len(t) >= 3 and t in hay:
            return True
    return False


def collect_for_facility(row: dict[str, str], existing_manual: dict | None = None) -> dict:
    fid = row["施設ID"].strip()
    name = row["施設名"].strip()
    category = row["施設カテゴリー"].strip()

    qid, commons_cat, curated_titles = resolve_wiki_and_wikidata(fid, name)
    if fid in SKIP_WIKI_CURATED_IDS:
        curated_titles = []
    exact_includes = EXACT_INCLUDE_TITLES.get(fid, [])
    if fid in EXACT_ONLY_IDS:
        curated_titles = list(exact_includes)
        cat_titles = []
    else:
        if exact_includes:
            curated_titles = list(dict.fromkeys(exact_includes + curated_titles))
        cat_titles = fetch_category_candidates(commons_cat) if commons_cat else []
    p18_first = curated_titles[0] if curated_titles else None

    curated_set = set(curated_titles)
    cat_set = set(cat_titles)

    candidate_titles = list(dict.fromkeys(curated_titles + cat_titles))
    search_titles: list[str] = []
    if fid not in EXACT_ONLY_IDS and len(candidate_titles) < 10 and fid not in SKIP_WIKI_CURATED_IDS and not (exact_includes and fid not in COMMONS_CATEGORY_OVERRIDES):
        sq = COMMONS_SEARCH_OVERRIDES.get(fid) or commons_cat or name
        search_titles = fetch_search_candidates(sq, limit=15)
        for st in search_titles:
            if st not in candidate_titles:
                candidate_titles.append(st)

    if not candidate_titles:
        return {
            "id": fid,
            "name": name,
            "wikidata_id": qid,
            "commons_category": commons_cat,
            "main": None,
            "gallery": [],
            "collected_count": 0,
        }

    # 最大75件までに制限して imageinfo 取得
    candidate_titles = candidate_titles[:75]
    info_map = fetch_imageinfo_batch(candidate_titles, thumb_width=500)

    valid_items: list[dict] = []
    seen_urls: set[str] = set()

    for title in candidate_titles:
        ii = info_map.get(title)
        if not ii:
            continue
        mime = ii.get("mime", "")
        if mime not in ALLOWED_MIMES:
            continue
        w = int(ii.get("width") or 0)
        h = int(ii.get("height") or 0)
        if w < 500 or h < 350:
            continue
        ratio = w / h
        if ratio < 0.55 or ratio > 2.8:
            continue
        meta = ii.get("extmetadata") or {}
        lic = strip_html(meta.get("LicenseShortName", {}).get("value") or meta.get("UsageTerms", {}).get("value"))
        if not lic or REJECTED_LICENSE_RE.search(lic) or not ACCEPTED_LICENSE_RE.search(lic):
            continue
        creator = strip_html(meta.get("Artist", {}).get("value") or meta.get("Credit", {}).get("value"))
        if not creator:
            creator = "Wikimedia Commons 投稿者"
        # 極端に長いHTML由来のauthor文字列を整える
        if len(creator) > 80:
            creator = creator[:77] + "..."
        desc = strip_html(meta.get("ImageDescription", {}).get("value"))
        cats = strip_html(meta.get("Categories", {}).get("value"))
        if not is_relevant_candidate(
            fid,
            name,
            title,
            desc,
            cats,
            commons_cat,
            from_curated=(title in curated_set),
            from_category=(title in cat_set),
        ):
            continue

        raw_url = normalize_wikimedia_thumb(ii.get("url") or "")
        thumb_url = normalize_wikimedia_thumb(ii.get("thumburl") or "") or raw_url
        if not raw_url.startswith("https://upload.wikimedia.org/wikipedia/commons/"):
            continue
        if raw_url in seen_urls:
            continue
        seen_urls.add(raw_url)

        aspect = classify_aspect(category, title, desc, cats)
        if aspect == "図版・配置図":
            # Commonsの古い地図・英語フロア図を混ぜない（図版は公式一次確認済みの和文SVGのみ使用）
            continue
        file_page = (
            "https://commons.wikimedia.org/wiki/"
            + urllib.parse.quote(title.replace(" ", "_"), safe=":(),-_.'")
        )
        lic_url = strip_html(meta.get("LicenseUrl", {}).get("value"))
        if not lic_url.startswith("https://") and not lic_url.startswith("http://"):
            lic_url = ""

        # スコアリング
        score = 0
        if title == p18_first:
            score += 90
        if title in curated_set:
            score += 50
        if title in cat_set:
            score += 30
        if 1.15 <= ratio <= 1.9:
            score += 25  # カードに適した横長比率
        if w >= 1200:
            score += 12
        if w >= 2000:
            score += 5
        if aspect == "外観・建築" and category != "庭園・植物園・自然観察園":
            score += 18
        if aspect == "庭園・周辺・季節" and category == "庭園・植物園・自然観察園":
            score += 22
        if re.search(r"(?:202[0-6]|201[89])", title):
            score += 8
        if re.search(r"(?:19\d\d|18\d\d|old|historic|archive)", title, re.I):
            score -= 15  # メイン写真は現代の風景を優先（ただしギャラリーには入り得る）

        dt_raw = strip_html(meta.get("DateTimeOriginal", {}).get("value"))
        date_str = ""
        m_dt = re.match(r"(\d{4}-\d{2}-\d{2}|\d{4}-\d{2}|\d{4})", dt_raw)
        if m_dt:
            date_str = m_dt.group(1)

        valid_items.append({
            "_title": title,
            "_score": score,
            "_is_landscape": ratio >= 1.0,
            "_raw_url": raw_url,
            "thumb_src": thumb_url,
            "source_url": file_page,
            "creator": creator,
            "license": lic,
            "license_url": lic_url,
            "aspect": aspect,
            "date": date_str,
            "width": w,
            "height": h,
            "caption": (
                f"{EXACT_CAPTION_OVERRIDES[fid]}"
                if fid in EXACT_CAPTION_OVERRIDES
                else build_japanese_caption(name, aspect, title, desc)
            ),
            "alt": f"{name}の{aspect}の写真（Wikimedia Commons）",
            "rights_status": "verified_commons",
        })

    if not valid_items:
        return {
            "id": fid,
            "name": name,
            "wikidata_id": qid,
            "commons_category": commons_cat,
            "main": None,
            "gallery": [],
            "collected_count": 0,
        }

    # メイン写真選出: 横長＆代表性（外観/庭園/P18）優先
    main_pool = sorted(
        valid_items,
        key=lambda x: (
            1 if x["_is_landscape"] else 0,
            x["_score"],
        ),
        reverse=True,
    )
    main_item = main_pool[0]

    # ギャラリー最大6枚: 異なる観点をラウンドロビンで優先選出し多角的に見せる
    remaining = [x for x in valid_items if x["_title"] != main_item["_title"]]
    by_aspect: dict[str, list[dict]] = {}
    for x in sorted(remaining, key=lambda it: it["_score"], reverse=True):
        by_aspect.setdefault(x["aspect"], []).append(x)

    gallery_items: list[dict] = []
    # メインと異なる観点をまず優先
    aspect_cycle = [a for a in ASPECT_ORDER if a != main_item["aspect"] and a in by_aspect]
    if main_item["aspect"] in by_aspect:
        aspect_cycle.append(main_item["aspect"])

    while len(gallery_items) < 6 and aspect_cycle:
        next_cycle: list[str] = []
        for a in aspect_cycle:
            bucket = by_aspect.get(a) or []
            if bucket and len(gallery_items) < 6:
                gallery_items.append(bucket.pop(0))
            if bucket:
                next_cycle.append(a)
        aspect_cycle = next_cycle

    chosen = [main_item] + gallery_items
    disp_map = fetch_display_urls([x["_title"] for x in chosen], width=1280)

    def finalize(x: dict) -> dict:
        src = disp_map.get(x["_title"]) or x["_raw_url"]
        return {
            "src": src,
            "thumb_src": x["thumb_src"],
            "alt": x["alt"],
            "caption": x["caption"],
            "aspect": x["aspect"],
            "credit": f"{x['creator']}（{x['license']}）",
            "creator": x["creator"],
            "license": x["license"],
            "license_url": x["license_url"],
            "source_url": x["source_url"],
            "date": x["date"],
            "rights_status": "verified_commons",
            "width": x["width"],
            "height": x["height"],
        }

    return {
        "id": fid,
        "name": name,
        "wikidata_id": qid,
        "commons_category": commons_cat,
        "main": finalize(main_item),
        "gallery": [finalize(g) for g in gallery_items],
        "collected_count": 1 + len(gallery_items),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Wikimedia Commons 権利確認済み写真収集スクリプト")
    parser.add_argument(
        "--area",
        choices=list(AREA_CONFIG.keys()),
        default="tokyo",
        help="対象都県コード (tokyo / saitama / kanagawa / chiba / ibaraki / tochigi / gunma)",
    )
    parser.add_argument("only_ids", nargs="*", help="特定施設IDのみ再取得する場合に指定")
    args = parser.parse_args()

    csv_name, area_name = AREA_CONFIG[args.area]
    csv_path = ROOT / "data" / "source" / csv_name
    out_path = ROOT / "data" / "areas" / args.area / "media_registry.json"

    rows = list(csv.DictReader(csv_path.open("r", encoding="utf-8-sig")))
    only_ids = set(args.only_ids)

    existing_records: dict[str, dict] = {}
    if only_ids and out_path.is_file():
        old = json.loads(out_path.read_text(encoding="utf-8"))
        existing_records = old.get("facilities", {})

    facilities: dict[str, dict] = dict(existing_records) if only_ids else {}
    print(f"=== {area_name} ({args.area}) 収集開始: {len(rows)}施設 ===", flush=True)
    for idx, row in enumerate(rows, 1):
        fid = row["施設ID"].strip()
        if only_ids and fid not in only_ids:
            continue
        rec = collect_for_facility(row)
        facilities[fid] = rec
        aspects = []
        if rec["main"]:
            aspects.append(rec["main"]["aspect"])
        for g in rec["gallery"]:
            if g["aspect"] not in aspects:
                aspects.append(g["aspect"])
        print(
            f"[{idx:03d}/{len(rows)}] {fid} ({row['施設名']}): "
            f"{rec['collected_count']}枚 cat={rec['commons_category'] or '-'} aspects={','.join(aspects) or '-'}",
            flush=True,
        )
        time.sleep(0.35)

    # 集計
    with_photos = sum(1 for r in facilities.values() if r.get("main"))
    total_photos = sum(int(r.get("collected_count") or 0) for r in facilities.values())
    aspect_counts: dict[str, int] = {}
    missing: list[str] = []
    single: list[str] = []
    for fid, r in facilities.items():
        cnt = int(r.get("collected_count") or 0)
        if cnt == 0:
            missing.append(f"{fid} ({r.get('name','')})")
        elif cnt == 1:
            single.append(f"{fid} ({r.get('name','')})")
        if r.get("main"):
            a = r["main"]["aspect"]
            aspect_counts[a] = aspect_counts.get(a, 0) + 1
        for g in r.get("gallery", []):
            a = g["aspect"]
            aspect_counts[a] = aspect_counts.get(a, 0) + 1

    payload = {
        "schema_version": 1,
        "updated_at": date.today().isoformat(),
        "policy": {
            "source": "Wikimedia Commons",
            "accepted_licenses": ["CC0", "CC BY", "CC BY-SA", "Public domain", "PD"],
            "note": "権利確認済みのオープンライセンス写真のみを収録。作者・ライセンス・原ページURLを保持。ローカル自作撮影WebPがある施設はそちらを最優先表示する。",
        },
        "summary": {
            "total_facilities": len(rows),
            "facilities_with_photos": with_photos,
            "facilities_without_photos": len(rows) - with_photos,
            "total_photos": total_photos,
            "aspect_counts": aspect_counts,
        },
        "facilities": facilities,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\n=== 収集サマリー ({area_name}) ===")
    print(f"写真あり施設: {with_photos}/{len(rows)} / 総写真数: {total_photos}")
    print(f"観点別内訳: {aspect_counts}")
    print(f"写真0枚 ({len(missing)}件): {missing}")
    print(f"写真1枚のみ ({len(single)}件): {single}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
