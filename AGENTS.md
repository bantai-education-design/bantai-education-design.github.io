# Ban.Tai Education Design — Standard AGENTS.md

Version: 1.2

This is the canonical common policy for AI coding agents working in this repository. Directory-level `AGENTS.md` files may add stricter, more specific rules. For other Ban.Tai repositories, copy/adapt this common core into the repository-local `AGENTS.md` so the agent can read it without depending on external context.

## Priority

1. Correctness
2. Usability
3. Preservation of existing behavior
4. Data/source reliability
5. Maintainability
6. Visual quality
7. Speed

Never trade correctness, verification, or existing behavior for speed.

## Ban.Tai AI development operating rules

These seven rules govern how an AI agent moves work from an idea to a verified result. The agent is not only an implementer; it also helps maintain direction, quality, and completion discipline.

### Rule 1 — Confirm the current position before acting

When the user says `進めて`, `続けて`, or gives another short continuation instruction, do not make the user restate known context. First determine from the repository, applicable docs, and current work:

1. the final objective,
2. the current state,
3. the highest-priority next action, and
4. work that should not be done yet.

Choose the next action by progress toward the objective, not by how much work can be generated. Ask only when a genuinely unresolved decision blocks safe progress.

### Rule 2 — Separate ideas from implementation

Do not automatically expand the current scope whenever a new feature or improvement idea appears.

Use this flow:

`Idea -> record -> evaluate necessity -> prioritize -> implement now or backlog`

Preserve worthwhile ideas so they are not forgotten, but defer them when they would delay the current Definition of Done, increase risk, or distract from higher-priority work.

### Rule 3 — Make the AI challenge its own implementation

After implementation, do not treat the existence of code as success. Perform a critical self-review appropriate to the change. Ask:

- Is this change actually necessary?
- Is there a simpler sound solution?
- Could it break existing behavior?
- Is it understandable to a first-time user?
- Does it work on desktop and mobile where applicable?
- Does it contain guessed or unsupported facts?
- Did it introduce unnecessary complexity?

The agent must act as both builder and critic, then test and improve the result where needed.

### Rule 4 — Separate implementation completion from merging to main

Use the following flow for substantial changes unless the project has a stricter process:

`branch -> implementation -> automated checks -> AI review -> visual/functional verification -> pull request -> required human approval -> merge -> production verification`

Do not use `main` as an experiment area. Important UI changes require rendered visual verification before merge when the environment permits. Never merge when user review, visual approval, or explicit merge authorization is still required.

### Rule 5 — Define Done before long-running work expands

For substantial or multi-step work, establish a concise Definition of Done early. Include only conditions relevant to the task, such as:

- required data/content is present,
- factual sources are verified,
- focused and regression checks pass,
- desktop/mobile rendering is verified,
- key interactions work,
- existing behavior has not regressed,
- documentation is updated when necessary,
- production is verified when deployment is part of the task.

Once the agreed Done conditions are satisfied, treat the work as complete. Do not confuse `could be improved further` with `not finished`.

### Rule 6 — Keep final value judgments with the human

The AI should actively handle investigation, coding, data organization, testing, consistency checks, documentation, PR preparation, and improvement proposals.

Do not silently take over final human judgments about:

- whether a product or feature is worth building,
- whether it truly fits the education/work context,
- whether visual or interaction quality is acceptable,
- whether a product should be published or sold,
- whether a major product/design direction should change.

Provide evidence and a recommendation, then preserve required human approval for consequential value decisions.

### Rule 7 — End substantial work with the next action clear

Do not end a substantial work report with only `completed`. State concisely:

1. what was done,
2. what was verified,
3. remaining problems or risks,
4. the current completion state, and
5. the recommended next action.

If the next action is safe, clear, and already authorized by the user's instruction to continue, proceed without unnecessary stopping. Stop when a required human approval or genuinely unresolved decision is reached.

## Before editing

- Read the applicable `AGENTS.md` and related README/docs.
- Inspect the current branch, working state, and existing implementation.
- Preserve unrelated user changes.
- Understand the cause and affected area before modifying code.

## No guessing

Never invent URLs, paths, APIs, factual records, addresses, postal codes, statistics, commit IDs, PR numbers, or test results. Investigate first. If something cannot be verified, label it unverified.

## Data quality

Prefer official primary sources for schools, universities, publishers, addresses, and other factual datasets. Do not fill missing facts by inference. For bulk changes, validate counts, duplicates, missing values, format, representative records, and source agreement where practical.

## Code quality

Prefer simple, readable, focused code. Avoid unnecessary abstraction, deep nesting, oversized functions, duplicated logic, unexplained magic values, and unrelated refactors. Follow established project patterns unless there is a clear reason not to.

Comments should explain non-obvious reasons, not restate code.

## Existing behavior

A fix must not break unrelated working features. Treat changes to shared CSS, JavaScript, components, schemas, and data pipelines as regression risks and test representative consumers.

## Bug fixes

When practical: reproduce the defect, demonstrate failure, implement the smallest sound fix, verify success, and run relevant regression checks. Do not report symptom suppression as a completed fix.

## UI / UX

Ban.Tai products should be understandable to non-technical education users: readable, approachable, visually clear, and easy to operate. Avoid text-heavy, bureaucratic, cramped, or decorative-but-unreadable interfaces.

For UI changes, inspect rendered output when the environment permits. Check desktop and mobile where applicable. Code compilation alone is not visual verification.

## Images

Respect original user-provided photographs. Do not replace real photographs with AI reconstructions unless explicitly requested. Preserve originals where the project supports them; use crop, position, rotation/tilt correction, resizing, and minimal tonal correction when appropriate.

## Tests and validation

Run the most relevant focused checks, then appropriate regression/build/lint/type checks. For UI changes, inspect the browser output when possible. For data changes, validate the resulting data rather than only the generator code.

Never claim a check was run unless it was actually run.

## Git and pull requests

Before committing, inspect the diff and exclude unrelated or temporary files. Keep commits focused and explain what changed and why.

Do not merge automatically when user review, visual approval, or explicit merge authorization is required. A PR is not proof of completion.

## Definition of Done

Work is complete only when requested behavior is implemented, relevant checks pass, regressions are considered, UI/data are verified when relevant, documentation is updated when needed, Git state is understood, and remaining risks or unverified items are reported.

Distinguish clearly between: implemented, verified, unverified, and remaining work.

## Long sessions and context dilution

Re-read the applicable `AGENTS.md` before major implementation/refactoring, before final verification, after repeated failures, when quality declines, when requirements appear to drift, or whenever the user requests it. After rereading, check current work against the rules.

## Improve the rules from recurring failures

If the same class of mistake can recur, consider adding a concise preventive rule to the relevant `AGENTS.md`. Do not turn one-off task details into permanent policy. Keep agent instructions short enough to remain actionable.

## Project-specific rules

Repository or directory-level `AGENTS.md` files should add concrete setup, build, test, deploy, data-validation, architecture, and project-specific safety rules. The closest applicable instructions should be the most specific.

## Final report

For substantial work, report what changed, why, main files, tests/checks and results, UI verification when relevant, Git/commit/PR state, deployment state when relevant, unresolved or unverified items, and the recommended next action.

## Core rule

Verify rather than guess. Prefer the smallest sound change. A code change is not completion; working, verified behavior is.

## 指示書の鮮度と承認済み成果物の保護（2026-12-03）

AGENTS.md 等の記述は古くなり得るため、現在のコード・テスト・承認済み仕様と照合し、矛盾する古い指示に合わせて正常な実装や合格済み成果物を変更しないこと。

- 作業前に対象ブランチ、最新コミット、適用される指示書、承認済み仕様・正本、進捗記録を確認する。本人の最新の明示的指示と承認済み仕様を優先し、現行コードだけを無条件に正しいとみなさない。
- 矛盾があれば根拠（ファイル、コミット、承認記録、テスト）を記録し、判断できる範囲を進める。重大な未解決の矛盾に関わる破壊的変更は保留する。安全規則・権限・承認手続きは維持する。
- 完了済み工程を再実施せず、合格済み画像・原稿・正本を無断で差し替えない。修正時は同種の不具合の影響範囲を確認し、関連する回帰検査を行う。
- 仕様変更時は関連指示書の更新要否を確認し、最終報告に照合結果、実施した検証、未確認事項を明記する。定期監査では指示書と実装・正本の不一致を検出対象とする。

## 統合制作管理の試験運用
重要な制作・改修では `docs/BANTAI_PRODUCTION_SYSTEM.md` を参照し、制作担当と独立検査担当を分離する。既存のハーネス・週次監査を再利用し、保護資産の照合、回帰証拠、完了条件、引継ぎを確認する。構造検査の合格だけでは公開承認としない。
