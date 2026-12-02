# Ban.Tai 統合AI制作管理システム（試験導入）

## 目的
制作担当と独立検査担当を分け、既存の Subagents・Hooks・長期作業ハーネス・週次監査を再利用する。正本や合格済み素材を守り、再発を防ぐ。公開・マージは従来の人間承認を維持する。

## 運用
1. 親AIは最新指示、承認済み仕様、対象リビジョン、既存成果物を照合し、完成条件と作業担当を記録する。
2. 制作AIは未完了工程のみを実行し、実際の検証結果を記録する。
3. 独立検査AIは制作AIと別の実行コンテキストで、成果物と証拠を読む。書籍は内容と紙面、画像は原画との一致、サイトは実画面とリンク、アプリは回帰テスト、DBは出典を確認する。未検証は NOT VERIFIED。
4. 失敗の原因と再発防止テストを紐付ける。承認済み資産の SHA-256 と承認記録は変更前に登録する。差し替えの承認がある場合のみ別途台帳を改訂する。
5. 検査ゲートを実行する。構造合格は独立性・証拠の真偽・美しさを自動保証しない。人間が最終承認する。
6. 引継ぎでは目的、仕様、リビジョン、完了済み、残作業、証拠、次の作業を記録し、次担当が照合する。
7. AI評価は実測した完了件数、修正回数、再発件数、費用・時間（取得可能な場合）を記録する。未測定は空欄。異なる難度の仕事を単純比較しない。

## 検査コマンド
Python 3.12: `python scripts/bantai_production_gate.py PATH_TO_RECORD --root PATH_TO_WORKSPACE`
単体テスト: `python -m unittest discover -s scripts -p 'test_bantai_production_gate.py' -v`

記録の例（架空の値。実際の合格を示さない）:
```json
{
  "objective": "制作目標",
  "approved_spec": "承認済み仕様の識別子",
  "revision": "対象コミットまたは版",
  "producer": "制作セッション識別子",
  "reviewer": "別の検査セッション識別子",
  "next_action": "次の具体的作業",
  "instruction_conflicts": [],
  "tasks": [{"id":"T1","status":"pending","evidence":""}],
  "incidents": [{"id":"I1","status":"NOT VERIFIED","regression_evidence":""}],
  "gates": {
    "specification":{"status":"NOT VERIFIED","evidence":""},
    "regression":{"status":"NOT VERIFIED","evidence":""},
    "quality":{"status":"NOT VERIFIED","evidence":""},
    "handoff":{"status":"NOT VERIFIED","evidence":""}
  },
  "protected_assets":[{"path":"approved/example.png","sha256":"","approval":""}]
}
```
保護対象は承認時に実ファイルから SHA-256 を取得する。空台帳は合格しない。記録・素材は適切な非公開領域に保持すること。公開リポジトリに未公開原稿、個人情報、Drive非公開URLや秘密情報をコミットしない。

## 展開と限界
既存週次監査の test_bantai_*.py 検査に単体テストが含まれる。実際のプロジェクト台帳登録、別AIの起動、証拠の真正性、Drive正本照合、現行コードと指示の意味上の不一致検出は運用で確認し、未検証を合格扱いしない。自動マージや自動出版は導入しない。
