# SDK 版のツールと日記の25操作

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](TOOLS.md) · [简体中文](TOOLS.zh-CN.md)

## 本棚を開く

`what_shaped_me_read` に `{}` を渡すと6編の一覧が返ります。1編を読むなら `{"article":"way_wave"}` のように指定します。`external_page_opened=false` は外部のサイトを開いていないという意味です。

引用するときは、その回に返った `source_ref` を同じ回のうちに使います。日記を書かなくても、読んだ記録が残る場合があります。以前の版を開くには、`article` と当時の `edition_sha256` の両方が必要です。別の版で代用することはありません。[題名と ID](SOURCES.ja.md)

## 日記を開く

`what_shaped_me_journal` では `op` と `fields_json` を分けます。後者は JSON オブジェクトを文字列にしたもので、既定値は `"{}"` です。成功すると `result`、失敗すると `error` が返ります。次の例では書き込まずに形式だけを確認します。

```json
{"op":"help","fields_json":"{\"about\":\"start\",\"check_fields\":true,\"category\":\"interest\",\"title\":\"波と富士\"}"}
```

`help` の `about` に操作名を入れると、項目と例を確認できます。形式が合っていても、権限や対象の有無によっては実行できません。

| 操作 | できること |
| --- | --- |
| `help` | 操作の一覧を見る、入力形式を確かめる |
| `list` | 状態や種類で題名と ID を探す |
| `next` | 次に振り返る候補を探す |
| `recall` | 同じ版の中にある言葉を検索する |
| `read` | 最新版と履歴を読む |
| `trace` | 指定した版までの根拠をたどる |
| `patterns` | 最近の行動と読んだ記録をまとめる |
| `start` | 興味、やり方、自己評価の話題を始める |
| `revisit` | 続きを書く、予想を振り返る |
| `revise` | 履歴を残し、新しい見方で検討を始める |
| `pause` | 期限なし、または1〜90日間休む |
| `resume` | 休止した話題を再開する |
| `withdraw` | 履歴を残して話題を取り下げる |
| `reviews` | 過去の自己評価を絞り込む |
| `reassess` | 以前の評価に訂正を加える |
| `questions` | 問いと回答を探す |
| `thread` | 関連する問いをたどる、件数を見る |
| `respond` | 問いに答える、または保留する |
| `answer_history` | 回答を訂正した経緯をたどる |
| `amend_answer` | 回答に対する評価を書き足す |
| `sources` | この回で使える引用情報を一覧にする |
| `source` | 引用した版を確認する |
| `audit` | 依頼に応じて出典をまとめて点検する |
| `related` | 依頼に応じて同じ資料を引用した記録を探す |
| `compare` | 同じ資料の版を比較する |

## 書き足すときの注意

- 一度のやりとりで変更できる日記は1件です。`pending_completion` は保存待ちです。更新前に `revision` を読み、`base_revision` に指定します。過去の版を参照するには `entry_revision` を使います。
- `category` は `interest`、`method`、`self_view` のいずれかです。`practice` を指定できるのは `method` のみです。SDK 版が扱うやり方は `read_material`、出典の種類は `material` です。
- `effect` は `open`、`supports`、`challenges`、`mixed` から選びます。`open` 以外では `thought` が必要です。
- 検索条件を変えずに `next_offset`、`next_before`、`next_cursor` のいずれかで次のページに進みます。期限切れのときは最初からやり直します。
- 休止後の再開には `resume` が必要です。取り下げた話題は再開できません。本文を表示せずに版を確かめるには `source` に `check_only=true` を指定します。

[4回の実例](EXAMPLES.ja.md) · [よくあるエラー](TROUBLESHOOTING.ja.md)
