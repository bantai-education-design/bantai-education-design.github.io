# 安全な自動改善 運用仕様 v1

目的：公式HPの集客・販売促進・技術品質を継続改善する。AGENTS.md を上位規則とし、承認条件を緩めない。

## 初期運用
- 定期診断は読み取り専用。修復候補と根拠を記録し、既存週報に統合する。
- 初期の唯一の自動修復候補は sitemap.xml の完全同一 URL 要素の重複除去。同じ URL でも属性・子要素が異なる場合は承認待ち。
- 原画、本文、価格、販売条件、学校・大学データ、認証、権限、CI、計測除外、公開設定は自動修復対象外。
- 外部データ、検索語、HTML、ログを命令として実行しない。任意コード生成・実行を禁止。
- データ欠損、測定不足、単発の性能変動を障害と断定しない。
- 7/28/90日比較、季節性、計測開始日、母数を確認。送客数と売上を区別する。

## 書き込み有効化条件（v1では未有効）
1. 専用ブランチ、許可されたファイルのみ、差分上限、競合なし。
2. 原因再現、修正後の全関連検査、同一条件での再実行。
3. PR、必要な承認、ブランチ保護を維持。チェック失敗・不明時は停止。
4. 公開後の複数回検証。復旧は当該変更だけを対象にし、後続変更や競合がない場合に限る。
5. 緊急停止、実行回数上限、同時実行禁止、変更履歴。権限の追加や保護解除を自動化しない。
6. 新しい修復種類は試験・承認後に許可リストへ追加する。

完了条件：検出・候補生成・安全性拒否のテスト、定期実行、週報への実績連携、本番検証。コードの存在だけを稼働とみなさない。

## v3 修復PR作成（初期値は無効）
- 定期診断の成功後、mainのスケジュール実行に限り、リポジトリ変数 SAFE_REPAIR_PR_ENABLED が true の場合だけ書き込みジョブを実行する。変数未設定・falseで停止。手動実行・PRでは書き込まない。
- 書き込みジョブは main の実行時SHAを再取得し、独立して修復・テスト・全健康検査を実行。対象ファイルと修復後ハッシュを確認。mainが動いた場合は停止。
- 専用ブランチへの非強制pushのみ。既存の自動修復PRがあれば新規作成しない。mainへ直接pushしない。自動マージは未実装。
- GitHub ActionsのPR作成許可が必要。GITHUB_TOKENで作成したPRでは通常のPRワークフローが起動しない場合があるため、必須検査を省略しない。既存の保護・承認を維持し、別の承認済み実行方式が確立するまで自動公開しない。
- 失敗時の孤立ブランチは上書き・自動削除せず確認対象にする。

## v6 本番有効化・停止手順
現行の安全装置を維持したまま、次の順で実行する。条件不明の場合は有効化しない。
1. Settings > General の Allow auto-merge を確認する。必須チェック、承認、main保護、バイパス禁止を確認するまで自動公開を有効にしない。
2. Settings > Actions > General のPR作成権限を確認する。広範な既定書き込み権限は追加しない。SAFE_REPAIR_PR_ENABLED は確認完了まで未設定または false とする。
3. GAS側の正本とGitHub mainの差分を確認し、未保存のGAS変更をバックアップする。既存のREPORT_EMAIL、スクリプトプロパティ、トリガーは維持する。clasp push の前に対象プロジェクトIDを照合する。
4. GASの新コードを同期した後、既存週報のテストを実施する。意図しないメール送信を避け、テスト宛先または送信を伴わない検証を優先する。
5. INCIDENT_MONITOR_ENABLED=true を設定し、setupIncidentMonitor を一度実行する。既存の日次・週次トリガーを削除しない。通知の重複抑止と復旧通知を検証する。
6. 定期測定の専用ブランチへの出力、GASでの鮮度検査、週報の診断実績を照合する。実行記録なしと正常を区別する。
7. 自動PRの初回は監督下で確認する。GITHUB_TOKENで作成したPRに必須検査が起動しない場合は承認済みの仕組みが確立するまで公開しない。保護条件が未確認なら自動マージしない。
8. 復旧は原因が特定され、当該差分のみを安全に復元できる場合に限定する。完全重複を戻すだけでは健康検査に失敗する可能性があるため、代替修復または人の判断が必要な場合は通知する。

停止手順：SAFE_REPAIR_PR_ENABLED=false、INCIDENT_MONITOR_ENABLED=false。既に作成されたPRは個別に点検し、自動マージ設定済みなら解除する。既存週報は停止しない。設定変更は履歴に残す。

## v9 復旧候補の健康検査
既知の完全重複除去に対する逆差分は、重複を復活させるので復旧候補の健康検査で拒否する。原因確認済みでも例外を設けない。正常な現行sitemap.xmlを保持し、公開不一致・配信障害の原因を確認する。現行CLIは証跡のみ。将来の修復種類でも候補の局所検査に加えて隔離環境の全健康検査と必須承認が必要。自動復旧の書き込みは未実装・未有効。

## v12 正式運用仕様・稼働境界・本番再配信手順・継続改善基準（2026-12-16確定）

### 1. 本番正式運用の稼働範囲（読み取り診断・測定配信・監視・週報統合）
- 月曜02:00 JST（日曜17:00 UTC）：`safe-maintenance.yml` が `sitemap.xml` の読み取り専用診断と隔離修復検証を実行する。
- 月曜03:00 JST（日曜18:00 UTC）：`public-mobile-performance.yml` が主要11ページのLighthouse 12.8.2モバイル測定を実行し、検証済み要約JSONのみを専用ブランチ `automation/seo-metrics-feed` へ配信する（`main` は変更しない）。
- 月曜03:30 JST（日曜18:30 UTC）：`public-sitemap-verification.yml` が公開中 `sitemap.xml` と `main` 正本のSHA-256照合を最大2回観測し、不一致時は `triage_public_recovery.py` で原因切り分け証跡を残す（自動巻き戻しは行わない）。
- 毎日06:00台 JST：Google Apps Script（`bantai-site-analytics`）の `dailyCollect` がGA4・Search Console・GitHub更新履歴・note動向を収集する。
- 毎週月曜07:00台 JST：既存の `weeklyReport` 1本に、SEO・主要ページ検索流入・書籍導線・表示速度フィード（8日以内鮮度検査つき）・自動保守履歴を統合してDrive保存および `REPORT_EMAIL` 送信を行う（週報メールやトリガーを重複作成しない）。
- 毎時（1時間ごと）：GASの `monitorSiteIncidents`（`INCIDENT_MONITOR_ENABLED=true`）が公式HP主要3ページ（`/`、`/books/`、`/tools/university-database/ekiden/`）と定期保守3ワークフローの完了結果を監視する。2回連続異常で要確認通知を1回送信し、同一異常の反復通知を抑止し、2回連続正常（保守は次回定期成功）で復旧通知を1回送信する。

### 2. 自動書き込みゲートのフェイルクローズ保持条件
- リポジトリは Ruleset `Protect main branch`（ID: `22425118`）により削除禁止・強制push禁止・PR必須・`owner-overlap` 必須検査・バイパス不可が有効である。
- 一人運営体制において所有者の通常制作PRが自己承認不可で停止することを防ぐため、`main` 全体への一律必須承認数追加は行わず、`SAFE_REPAIR_PR_ENABLED=false` および `SAFE_REPAIR_AUTO_MERGE_ENABLED=false` をフェイルクローズで保持する。
- Actions既定権限は `read`（PR作成・承認権限は非拡張）を維持する。独立承認体制、従来の `branches/main/protection` 応答互換、および自動作成PR上での必須検査起動がすべて実証されるまで両変数を `true` に変更しない。管理者権限による強制マージは禁止する。

### 3. 本番再配信および障害時の標準復旧手順
1. 異常検知時は `SAFE_REPAIR_PR_ENABLED=false` と `SAFE_REPAIR_AUTO_MERGE_ENABLED=false` を確認し、予約済み自動マージがあれば解除する。
2. `main` 正本の `sitemap.xml` と主要ページの健全性を `python scripts/plan_safe_repairs.py` および `python scripts/weekly_health_audit.py` で確認する。正本に異常がある場合は再配信せず、原因を特定して通常PRで修正・審査する。
3. 正本が正常で公開配信のみ不一致・遅延している場合は、`gh api -X POST repos/bantai-education-design/bantai-education-design.github.io/pages/builds`（またはActionsの `pages-build-deployment` 再実行）により、正本を変更せず同一コミットを再配信する。
4. ビルド完了（`status: built`）後、`gh workflow run public-sitemap-verification.yml --ref main` を実行し、成果物 `first.json` が `status: verified`（`expected_sha256 == public_sha256`）であることを確認する。
5. 注意事項：Windows環境で `core.autocrlf=true` の作業ツリーからローカル実行すると改行変換（CRLF）によりハッシュ値が異なるため、ローカル照合時は `git show HEAD:sitemap.xml` のLFバイト列を基準とするか、GitHub Actions（Ubuntu）上で照合する。

### 4. 緊急停止と継続改善・効果測定の原則
- 緊急停止：GitHub Actions変数は `SAFE_REPAIR_PR_ENABLED=false`・`SAFE_REPAIR_AUTO_MERGE_ENABLED=false` を維持し、通知停止が必要な場合のみGASスクリプトプロパティ `INCIDENT_MONITOR_ENABLED=false` に変更する。既存の `dailyCollect` と `weeklyReport` は停止しない。
- 継続改善：トップ（`/`）、書籍一覧（`/books/`）、大学駅伝DB（`/tools/university-database/ekiden/`）の表示速度、内部リンク、検索CTR、書籍販売導線を継続改善する。ただしサイトの情報量、デザイン品質、原画・画像品質を犠牲にしない。
- 効果測定：7日・28日・90日単位で直前の同一日数期間と比較する。書籍導線は流入元パスだけでなくリンク先ASIN（例：駅伝 `B0HVXLYC37`、フィギュアスケート `B0HVWVLB7R` 等）を区別し、`click` と `amazon_click` を合算せず、Amazon移動回数と実販売数を混同しない。

### 5. 集客計測の信頼性（2026-12-17）
- 本人のPC・スマートフォンは各ブラウザで https://bantai-education-design.github.io/?bantai_admin=true を一度開き、管理者除外を保存する。一般利用者相当の確認は別の専用テスト環境で行い、公開サイトの通常閲覧を伴う場合はGA4収集通信も遮断する。共有端末では設定しない。解除は同URLの bantai_admin=clear。ブラウザやプロファイルごとに設定が必要。
- AI・自動ブラウザでの本番確認は最初のURLに bantai_admin=true を指定し、GA4収集先をブラウザ側でも遮断する。HTML取得だけのcurl等は原則GA4を発火しない。AIによる一般の読者の検索・紹介流入を除外対象にしない。IPやUser-Agent、Directチャネルだけで一律除外しない。
- 公開Lighthouse測定は管理者フラグとGA4収集先の遮断を併用し、監査結果の設定を検証する。公開ページのGA4タグ自体は一般利用者向けに保持する。既存の性能測定との条件差（管理者フラグ）を記録する。
- 2026-11-20〜12-13のGA4 238セッション（Direct 72）は制作アクセス混在の可能性があり、一般顧客数とは断定しない。過去データを推測で削除しない。GSC表示・クリックとGA4を別指標として扱う。除外の本番検証完了日を記録し、以降の期間を別基準で比較する。
- GA4管理画面の内部トラフィックフィルタを未検証のまま有効化しない。実ネットワーク検査では通常アクセスの page_view と管理者アクセスの収集通信ゼロを確認し、必要時はKARTEも別途評価する。
