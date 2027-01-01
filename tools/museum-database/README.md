# 博物館・美術館・動物園・庭園・工場見学 総合データベース（関東1都6県・284施設版）

Ban.Tai Education Design（運営・著者表記：磐 田井［よみ：ばん たい］）の公式HPで公開する、東京都106・埼玉県35・神奈川県35・千葉県35・茨城県25・栃木県24・群馬県24の計284施設を対象とした総合データベースです。
学校の調べ学習・校外学習だけでなく、一般の大人、シニア世代、家族連れ、三世代のお出かけや生涯学習の行き先探しにも利用できます。

## ファイル構成

- index.html：メイン画面（都道府県・エリア・条件チェック・自由検索・並び替え・詳細モーダル・写真／図版ライトボックス）
- styles.css：専用スタイル（.mdb-* スコープで共通CSSと分離）
- app.js：7都県並列読込・リアルタイム検索・絞り込み・並び替え・多観点写真ギャラリー・構成図表示・ライトボックス（ゼロ外部依存、XSS対策済み）
- data/index.json：関東1都6県全体および都県別・サブエリア別・6カテゴリー件数、一次確認状況、写真／構成図サマリー
- data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/list.json：各都県の一覧カード・検索用軽量JSON（search_text・サムネイル・写真枚数・構成図有無を含む）
- data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/items/{facility-id}.json：個別詳細JSON（1施設1ファイル・計284件）
- data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/media_registry.json：権利確認済みWikimedia Commons写真台帳（観点タグ・クレジット・ライセンス・出典URL付き）
- data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/diagrams_registry.json：公式案内に基づく概念構成図・部屋割り／ゾーン解説レジストリ
- data/bundle.js：ローカル（file://）確認用の関東1都6県統合フォールバックデータ（HTTP時はfetch失敗時のみ読込）
- data/areas/tokyo/bundle.js：後方互換用・東京単体フォールバックデータ
- data/source/{tokyo_100,saitama_30,kanagawa_30,chiba_30,ibaraki_20,tochigi_20,gunma_20}_master.csv：一次確認結果を反映したマスタCSV（既存ファイル名を維持したまま計284行へ拡張・29列：正本27列＋料金案内URL・一次出典URL）
- scripts/csv_to_json.py：7都県CSV書き出し＋写真／構成図レジストリから3層JSONおよび bundle.js を再生成する変換スクリプト
- scripts/collect_commons_media.py：Wikimedia Commonsからオープンライセンス写真を都県・観点別に収集する補助スクリプト（`--area {tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}`）
- scripts/generate_diagrams.py：東京主要施設の純日本語SVG構成図および diagrams_registry.json を生成するスクリプト
- scripts/generate_kanto_diagrams.py：埼玉・神奈川・千葉の主要施設（各2施設・計6施設）の純日本語SVG構成図および diagrams_registry.json を生成するスクリプト
- scripts/generate_north_kanto_diagrams.py：茨城・栃木・群馬の主要施設（各2施設・計6施設）の純日本語SVG構成図および diagrams_registry.json を生成するスクリプト
- scripts/generate_flower_park_diagrams.py：関東フラワーパーク拡張の主要2施設（HANA・BIYORI／いばらきフラワーパーク）の純日本語SVG構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト
- scripts/generate_illumination_park_diagrams.py：関東イルミネーションパーク拡張のうち写真未収録施設の純日本語SVG構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト
- scripts/generate_factory_tour_diagrams.py：写真1枚のみの人気工場見学6施設および道の駅ららん藤岡（計7施設）の純日本語SVG構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト
- scripts/generate_remaining_10_diagrams.py：写真1枚のみ・構成図未収録の残施設（計10施設）の純日本語SVG構成図を生成し、各都県の diagrams_registry.json へマージするスクリプト
- assets/images/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/：自作写真・許諾済み写真（WebP形式）の保存先（存在時はCommons写真より最優先）
- assets/diagrams/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/：純日本語SVG構成図・配置図・見学動線図の保存先

## CSVからJSON一式を再生成する手順

関東1都6県のマスタCSVをまとめて変換する場合は、引数なしで実行します。

```bash
python3 tools/museum-database/scripts/csv_to_json.py
```

単一CSVを指定して東京単体互換モードで実行する場合は、引数にそのパスを指定します（従来の27列CSVでも、一次出典列付きの29列CSVでも動作します）。

```bash
python3 tools/museum-database/scripts/csv_to_json.py /path/to/exported.csv
```

引数なしで実行すると、各都県の `media_registry.json`・`diagrams_registry.json`・ローカル自作WebPの有無を統合し、以下が一括で再生成されます。

1. tools/museum-database/data/index.json
2. tools/museum-database/data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/list.json
3. tools/museum-database/data/areas/{tokyo,saitama,kanagawa,chiba,ibaraki,tochigi,gunma}/items/*.json
4. tools/museum-database/data/bundle.js（および互換用の data/areas/tokyo/bundle.js）

## 写真・構成図の追加および権利確認ルール

- 自作写真の優先配置：assets/images/{area_code}/{施設ID}/main.webp（WebP形式、横幅1200px前後、比率16:9または4:3）。ファイルが存在する場合は自動的にメイン写真として最優先されます。
- Wikimedia Commons写真の併用：CC0・CC BY・CC BY-SA・パブリックドメインなど再利用許諾が確認できる写真のみを登録し、撮影者・ライセンス名・ライセンスURL・出典URLを詳細画面に明記します。無許諾写真や仮画像、別施設の流用写真は掲載せず、該当写真が見つからない施設は null としてカテゴリーアイコンで代替表示します。
- 構成図・配置図（SVG）：公式フロアマップや公式館内案内で確認できた事実のみに基づき、英字を含まない純日本語の概念図として作成し、公式フロアマップへの導線と「最新・詳細は公式フロアマップを確認」の注記を添えます。

## 一次確認と更新方針

- 料金・割引・無料デー・予約区分・撮影ルール・公式サイトURLは、各施設の公式サイト（一次資料）で確認した事実のみを反映します。
- 未確認の項目は空欄のまま保持し、JSON変換時に「公式サイトにて確認中」と明示表示します。
- 企画展の会期や変動しやすい特別展料金表、単発イベント日程はDB本体に持たせず、公式サイトへの導線に委ねます。
- 詳細画面の料金欄付近には「対象は主に常設展・通常入園です。特別展や最新条件は公式サイトをご確認ください。」の共通注記を必ず表示します。
