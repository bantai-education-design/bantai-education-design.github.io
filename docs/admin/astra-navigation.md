# トップ画面と共通ナビゲーション

公式トップは assets/images/astra-classroom.webp を背景に、assets/js/astra-flight.js で紙飛行機を描く。設定はブラウザーごとに記憶する。動きを減らす設定では初期停止し、スクロールで表示範囲を離れた場合とタブが非表示の場合も描画を休止する。元の製品紹介はアプリ欄に配置。

assets/site.js は標準ヘッダーを持つページでのみ7つの入口を整える。追加の入口は「その他」に残す。既存の管理ボタンはメニュー外で従来の表示条件を守る。書籍一覧は data-menu-only を指定。競技専用のナビゲーションは対象外。

変更時は Ban.Tai homepage and navigation の Chrome 検査で折り返し・開閉・動きの停止を確認し、astra-screens の画面を点検する。外部計測を遮断した検査であり、公開後の速度は別途 Public mobile performance audit で確認する。
