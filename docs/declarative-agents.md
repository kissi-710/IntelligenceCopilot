# 宣言型エージェント (公式ドキュメントのまとめ)

- 確認日: 2026-11-30。取得用サブエージェントの報告を元に要約した。正確な文言は原文で確認する。
- スキルの詳細は [declarative-agent-skills.md](declarative-agent-skills.md)。
- 各節の出典番号は、末尾の「出典」に対応する。

## 1. 宣言型エージェントとは [1]

- Microsoft 365 Copilot を基盤に、目的、指示、ナレッジ、対応する操作を定義して作る、特定の目的向けの会話型エージェント。プラグインの構成要素にもできる。
- 動く場所は Microsoft 365 Copilot と対応する Microsoft 365 アプリ。

| 構成要素 | 内容 |
|----------|------|
| 識別と振る舞い | 名前、目的、指示、会話の開始例、制約、見た目 |
| ナレッジ | 回答の根拠にする承認済みの情報源 |
| 機能 | アクション、スキル、コネクタ、ツール |
| 配布情報 | 対応する Microsoft の画面に表示するための情報 |

向く場合: 決まった利用者向けの専用の会話体験で、一貫した指示、厳選したナレッジ、選んだ機能が必要なとき。
向かない場合: 既存の機能や承認済みエージェントで足りるとき。オーケストレーション、モデル、ホスティング、UI を完全に制御したいとき (カスタムエンジンエージェントと比較する)。

政府向けクラウド: GCC は全面対応。GCCH は Agents Toolkit 製と Agent Builder に対応。DoD は Agents Toolkit 製のみ。

## 2. 利用条件と料金 [3]

| 利用形態 | 内容 |
|----------|------|
| Microsoft 365 + Copilot アドオン | 全機能 |
| Microsoft 365 Copilot Business | 中小企業向けの単独 SKU |
| Microsoft 365 E7 | E5、Copilot、Agent 365 のまとめ |
| 従量課金 (Copilot Credits) | テナントのデータを根拠にするエージェントは課金。公開データや指示だけなら無料。Azure サブスクリプションと課金ポリシーが必要。GCC / GCCH は非対応 |
| Copilot アドオンなし | Copilot Chat の入口が表示されることはあるが、エージェントの作成はできない |

料金表については、プラグイン開発環境のページ [3] と Agent Builder のスキル追加のページ [8] で説明が異なる。[8] は、対象の Microsoft 365 サブスクリプションと Copilot Chat があれば、Copilot アドオンのライセンスは不要としている。利用する組織の条件で確認する。

| 機能 | 課金なし | 従量課金 | Copilot ライセンス |
|------|:---:|:---:|:---:|
| 指示、カスタムアクション、コードインタープリター、画像生成、Web 検索、MCP Apps | ○ | ○ | ○ |
| コネクタ、SharePoint、埋め込みファイル、Dataverse のナレッジ | × | ○ | ○ |
| メール、人、Teams のメッセージと会議のナレッジ | × | × | ○ |

金額は記載されていない。

## 3. 指示の書き方 [2]

指示は **8,000 字以内**。制限を避けるために、指示を SharePoint などのナレッジに置かない (ナレッジの内容は指示として信頼されず、遮断や無害化の対象になる)。

書く前に決めること: 達成する目標、利用者の作業の流れ、流れごとの手順。

| 区分 | 項目 |
|------|------|
| 必須 | 目的、全体の指針 (方向、口調、制限)、スキル |
| 必要に応じて | 段階的な手順、エラーと限界、フィードバック、対話例、独自の用語、締めと追加対応 |

書き方:

- してほしいことを、具体的な動詞で書く。
- 手順の各段階に、目標、行動 (使うツール)、次へ進む条件を書く。
- 順序のない作業は箇条書き、順序がある場合だけ番号付きにする。
- 1 つの指示には 1 つの動作。
- 口調、長さ、出力形式を指定する。
- Markdown を使う: 見出し、箇条書き、ツール名はバッククォート、重要事項は太字。
- 用語や略語を定義する。各段階で使う機能やナレッジを名指しする。
- スキルの手順は指示に重複して書かず、概要で参照する。
- 複雑な作業には例を 2 つ以上入れる (例外を含める)。
- モデルの内蔵知識を抑えるには、マニフェストの `discourage_model_knowledge` を `true` にする。

推論の深さは言葉で調整する: 深くは「分析、導出、評価、段階的に考える」、速くは「短く、推論を書かない」。

よくある失敗: ツールの使いすぎ (入力がそろわなければ質問する、と書く)、同じ言い回し (例を増やすか外す)、冗長 (制約と簡潔な例を足す)。順序を勝手に変える場合は、文字どおり実行する指定を先頭に置く。

反復: 作成 → 公開 (責任ある AI の検証を受ける) → テスト (開始例、指示の順守、対象外の依頼) → 改善。モデルは定期的に新しくなり、振る舞いが変わりうる。

## 4. 作成手段 [3][4][5]

| 手段 | 位置づけ |
|------|----------|
| Agent Builder | ノーコード。Microsoft 365 Copilot 内で作る |
| Work IQ Dev Tools (WIQD) | コードで開発する場合の推奨手段 |
| Microsoft 365 Agents Toolkit | VS Code か CLI とマニフェストで作る従来の手順 |
| Copilot Studio | 外部サービスのアクションやワークフローをローコードで作る場合 |

### Agent Builder [4][8]

- Microsoft 365 Copilot の「New agent」から、自然言語、手動設定 (Configure)、テンプレートのいずれかで始める。
- 「Try it」タブで試す (名前、説明、指示が必要)。
- 外部サービスのアクションは作れない。Copilot Studio へのコピーを案内している。

| 設定 | 制限 |
|------|------|
| 名前 | 30 字 |
| 説明 | 1,000 字 |
| 指示 | 8,000 字 |
| アイコン | PNG、最大 192×192 px、1 MB |
| 応答モード | Auto (既定) / Quick response / Think deeper |
| スキル | 8 個、ZIP は 1 個 50 MB まで、`SKILL.md` は 2 万字未満 |

スキルは Configure → Skills → Add で追加する。

### Agents Toolkit [5][9]

前提: カスタムアプリのアップロードを許可したテナント、VS Code、Agents Toolkit 拡張。政府向けテナントはこの手段で公開できない。

1. Create a New Agent/App → Declarative Agent → No Action
2. フォルダとアプリ名を指定する。
3. Lifecycle → Provision
4. https://m365.cloud.microsoft/chat でエージェントを選んで試す。

スキルを追加する場合は、マニフェスト v1.9 と環境変数 `TEAMSFX_AGENT_SKILLS=true` が必要。アプリ全体で 10 MB まで。プロビジョニングの成功は動作の確認にならない。

### WIQD の開発環境 [3]

Node.js 24.15 以降と npm、Windows では PowerShell 7 以降、Copilot を使える Microsoft 365 アカウント。確認は `wiqd --version` と `wiqd doctor`。

## 5. マニフェスト (v1.9) [6]

JSON で書く。スキーマ: https://developer.microsoft.com/json-schemas/copilot/declarative-agent/v1.9/schema.json

| プロパティ | 必須 | 内容と制限 |
|------------|:---:|------------|
| `version` | ○ | `v1.9` |
| `name` | ○ | 100 字以内 |
| `description` | ○ | 1,000 字以内 |
| `instructions` | ○ | 8,000 字以内 |
| `id` | | 文字列 |
| `capabilities` | | 種類ごとに 1 個まで |
| `conversation_starters` | | 12 個まで。`text` 必須、`title`、`depends_on` は任意 |
| `actions` | | 1〜10 個。`id` と `file` が必須 |
| `agent_skills` | | 8 個まで。各要素は `folder` |
| `behavior_overrides` | | 提案の無効化、`discourage_model_knowledge`、`default_response_mode` |
| `disclaimer` | | `text` は 500 字以内 |
| `editorial_answers` | | `url` か `answers` (300 件まで) の一方 |
| `worker_agents` | | プレビュー。`id` と `file` の一方 |
| `user_overrides` | | `path` と `allowed_actions` (`remove` のみ) |
| `sensitivity_label` | | 未有効。埋め込みファイル向け |

共通の規則: 指定がない文字列は 4,000 字以内。未定義のプロパティがあると無効。

### スキルの登録

```json
{
  "agent_skills": [
    { "folder": "./skills/repair-lookup" },
    { "folder": "./skills/ticket-analysis" }
  ]
}
```

`folder` はマニフェストからの相対パス。`/` で区切り、`../` は使えない。指す先に `SKILL.md` が必要。

### 機能 (`capabilities`) の名前

| 名前 | 主な設定と制限 |
|------|----------------|
| `WebSearch` | `sites` は 4 件まで。URL のパスは 2 階層まで、クエリ不可 |
| `OneDriveAndSharePoint` | 対象を URL か ID で指定 |
| `GraphConnectors` | `connections` |
| `TeamsMessages` | `urls` は 5 件まで |
| `Email` | 共有・グループメールボックス (25 件まで)、フォルダ。読み取り専用 |
| `EmailActions` | 名前のみ |
| `People` | `include_related_content` |
| `Meetings` | `items_by_id` は 5 件まで |
| `MeetingActions` | 名前のみ |
| `Dataverse` | `knowledge_sources` |
| `ScenarioModels` | `models` 必須 |
| `Fabric` | 名前のみ |
| `EmbeddedKnowledge` | `files` 必須 (v1.9)、10 件まで、1 件 1 MB まで。Word、PowerPoint、Excel、テキスト、PDF |
| `GraphicArt` / `CodeInterpreter` | 名前のみ |

v1.8 からの変更として記載されているのは、`agent_skills` と `Fabric` の追加。

## 6. テストと公開 [3][7]

- 開発者モード: Copilot Chat で `-developer on` / `-developer off`。Copilot ライセンスが必要。オーケストレーターの選択を調べる診断用。

| 公開の方法 | 内容 |
|------------|------|
| テスト用の共有 | 自分か指定ユーザー。組織全体は管理者の承認が必要 |
| 組織内に公開 | Microsoft 365 管理センターで審査 |
| 一般公開 | Partner Center から Microsoft Marketplace へ。利用側の管理者による導入が必要 |

公開のページ [7] はプラグイン全般の説明。

## 7. このプロジェクトへの影響 (ここからは Claude の考察)

| 事実 | 影響 |
|------|------|
| マニフェストは JSON | Agents Toolkit を使う場合は `agent_skills` に 2 つのスキルを登録する。別の YAML は、読んだ範囲では求められていない |
| Agent Builder の名前は 30 字 | エージェント名は 30 字以内にすると、どの手段でも使える |
| 指示は具体的な動詞と段階で書くことを推奨 | `AGENT.md` を [2] の観点で点検できる |

## 8. 読んでいない・記載がないこと

- Agent Builder で作ったエージェントの共有手順
- アプリパッケージの全ファイル構成
- マニフェスト v1.7、v1.8 のページ
- Agent Builder と Agents Toolkit を直接比較した公式の表 (4 節の比較は各ページの内容の整理)

## 出典

| No. | ページ | ページの日付 |
|-----|--------|--------------|
| 1 | https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/overview-declarative-agent | 2026-11-16 |
| 2 | https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-instructions | 2026-11-09 |
| 3 | https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/prerequisites | 2026-11-16 |
| 4 | https://learn.microsoft.com/en-us/plugins/agent-builder-build-agents | 2026-11-16 |
| 5 | https://learn.microsoft.com/en-us/plugins/build-declarative-agents | 2026-11-16 |
| 6 | https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-manifest-1.9 | 2026-11-16 |
| 7 | https://learn.microsoft.com/en-us/plugins/publish | 2026-11-16 |
| 8 | https://learn.microsoft.com/en-us/plugins/agent-builder-add-skills | 2026-11-16 |
| 9 | https://learn.microsoft.com/en-us/plugins/build-declarative-agents-add-custom-skills | 2026-11-16 |
