# 博物館・美術館・動物園・庭園・工場見学 総合データベース（東京都100施設版）

Ban.Tai Education Design（運営・著者表記：磐 田井［よみ：ばん たい］）の公式HPで公開する、東京都内100施設を対象とした総合データベースです。
学校の調べ学習・校外学習だけでなく、一般の大人、シニア世代、家族連れ、三世代のお出かけや生涯学習の行き先探しにも利用できます。

## ファイル構成

- index.html：メイン画面（検索・条件チェック・並び替え・詳細モーダル）
- styles.css：専用スタイル（.mdb-* スコープで共通CSSと分離）
- app.js：リアルタイム検索・絞り込み・並び替え・詳細モーダル表示（ゼロ外部依存、XSS対策済み）
- data/index.json：エリア・6カテゴリー件数および一次確認状況サマリー
- data/areas/tokyo/list.json：一覧カード・検索用の軽量JSON（search_text を含む）
- data/areas/tokyo/items/{facility-id}.json：個別詳細JSON（1施設1ファイル・100件）
- data/areas/tokyo/bundle.js：ローカル（file://）確認用フォールバックデータ（HTTP時はfetch失敗時のみ読込）
- data/source/tokyo_100_master.csv：一次確認結果を反映したマスタCSV（29列：正本27列＋料金案内URL・一次出典URL）
- scripts/csv_to_json.py：CSV書き出しから3層JSONおよび bundle.js を再生成する変換スクリプト
- assets/images/tokyo/：自作写真・許諾済み写真（WebP形式）の保存先

## CSVからJSON一式を再生成する手順

Googleスプレッドシート「東京100施設_博物館・美術館総合DB管理シート」の「施設マスタ（東京100施設）」タブをCSV形式で書き出し、以下のコマンドを実行します（従来の27列CSVでも、一次出典列付きの29列CSVでも動作します）。

```bash
python3 tools/museum-database/scripts/csv_to_json.py tools/museum-database/data/source/tokyo_100_master.csv
```

任意のCSVファイルを使う場合は、引数にそのパスを指定します。

```bash
python3 tools/museum-database/scripts/csv_to_json.py /path/to/exported.csv
```

実行すると以下が一括で再生成されます。

1. tools/museum-database/data/index.json
2. tools/museum-database/data/areas/tokyo/list.json
3. tools/museum-database/data/areas/tokyo/items/*.json
4. tools/museum-database/data/areas/tokyo/bundle.js

## 写真の追加ルール

- 保存先：assets/images/tokyo/{施設ID}/main.webp
- 推奨仕様：WebP形式、横幅1200px前後、比率16:9または4:3
- 未撮影・未許諾の施設はメイン写真パスを空欄（JSON上は null）とし、カテゴリーアイコンで代替表示します。仮画像や無許諾写真の流用は禁止です。

## 一次確認と更新方針

- 料金・割引・無料デー・予約区分・撮影ルール・公式サイトURLは、各施設の公式サイト（一次資料）で確認した事実のみを反映します。
- 未確認の項目は空欄のまま保持し、JSON変換時に「公式サイトにて確認中」と明示表示します。
- 企画展の会期や変動しやすい特別展料金表、単発イベント日程はDB本体に持たせず、公式サイトへの導線に委ねます。
- 詳細画面の料金欄付近には「対象は主に常設展・通常入園です。特別展や最新条件は公式サイトをご確認ください。」の共通注記を必ず表示します。
