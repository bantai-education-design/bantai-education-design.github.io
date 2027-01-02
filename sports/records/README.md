# Ban.Tai SPORTS 公式記録アーカイブ共通仕様

今後の複数競技（フィギュアスケート、駅伝、大相撲、体操、フェンシング、バレーボール、バスケットボール、バドミントン等）の公式大会記録を、統一されたURL・データ形式・デザイン・検証手順で追加・公開するための共通基盤です。

## 1. ディレクトリとURL構成

- 共通ハブ：`/sports/records/`（`sports/records/index.html`）
- 競技×年度ページ：`/sports/records/<sport-id>/<year>/`（例：`sports/records/figure-skating/2026/index.html`）
- レジストリ正本：`sports/records/data/registry.json`
- 競技別データ正本：`sports/records/data/<sport-id>-<year>.json`
- 共通スタイル・操作JS：`sports/records/assets/records.css`、`sports/records/assets/records.js`
- 静的HTML生成スクリプト：`scripts/build_sports_records.py`
- 整合性・検算テスト：`scripts/test_sports_records.py`

## 2. 一次出典とデータ正確性の原則

1. すべての順位・得点・タイム・勝敗は、国際競技連盟（ISU等）または国内統括団体（JSF・JAAF・日本相撲協会等）の一次公式リザルトから転記・取得する。
2. 記憶や推測で欠落スコアを補完しない。対象外とした大会範囲（地域予選等）は `coverageNote` に明記する。
3. 各大会・各区分に `sourceUrl`（一次公式リザルトURL）と `verifiedAt`（確認日）を必須とする。
4. 合計点と内訳（例：SP＋FS＝総合）が検算可能な競技では、生成時に誤差検査を実施する。

## 3. 新しい競技・年度の追加手順

1. 一次公式リザルトを取得し、`sports/records/data/<sport-id>-<year>.json` を作成する。
   - 列構成は `events[].divisions[].columns` で競技ごとに自由に定義できる（例：フィギュアは 順位／選手名／国・所属／総合／SP／FS、駅伝は 順位／大学名／往路／復路／総合タイム、大相撲は 番付／四股名／勝敗／備考 等）。
2. `sports/records/data/registry.json` の該当競技 `editions` に年度エントリを追加し、公開準備が整ったもののみ `status: "published"` とする（未作成は `planned` のまま）。
3. 以下を実行してHTMLを再生成し、検査する。
   - `python scripts/build_sports_records.py`
   - `python scripts/test_sports_records.py`
   - `python scripts/check_ga_tracking.py`
   - `python scripts/build_site_search_index.py`
   - `sitemap.xml` へ新URLを追加し、`python scripts/build_split_sitemaps.py` を実行する。
4. ブラウザ（PC・スマホ幅）で表示・絞り込み・検索・印刷を確認し、PRを作成して必須検査合格後にマージする。
