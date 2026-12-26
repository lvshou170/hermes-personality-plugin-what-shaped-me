# 波が主役？　日記を4回のやりとりで読み返す

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](EXAMPLES.md) · [简体中文](EXAMPLES.zh-CN.md)

SDK 版を入れた新しいローカル会話で、引用した言葉を一つずつ送ってみてください。各回の返事が終わってから次に進みます。JSON はツールを直接試す開発者向けです。

## 1. まずは第一印象を残す

> 本棚の way_wave を読んでみて。大きな波に真っ先に目が行くね。「波と富士」という題で興味を持ったことを日記に書いて、今読んだ一編を出典に添えてくれる？

まず `what_shaped_me_read` を呼びます。

```json
{"article":"way_wave"}
```

この回に返った `source_ref` を `<REF>` に入れます。取得できなければ値を作らずに止めます。以下はすべて `what_shaped_me_journal` に渡す引数です。

```json
{"op":"start","fields_json":"{\"category\":\"interest\",\"title\":\"波と富士\",\"thought\":\"大きな波に、真っ先に目が行く。\",\"source_ref\":\"<REF>\"}"}
```

`result.id` を控え、以降の `<ID>` に入れます。`pending_completion` は保存待ちです。

## 2. 山のほうにも目を向ける

> 「波と富士」の続きを考えたい。あの小さな富士山があるからこそ、波の大きさがわかるんじゃないかな。最初の見方に対する別の意見として、書き足しておいて。

```json
{"op":"read","fields_json":"{\"id\":\"<ID>\"}"}
```

`result.revision` が 1 かどうか確かめます。すでに別の更新があれば、最新の内容を読んでからやり直します。

```json
{"op":"revisit","fields_json":"{\"id\":\"<ID>\",\"base_revision\":1,\"effect\":\"challenges\",\"thought\":\"小さく描かれた富士山があるから、波の大きさがわかる。\"}"}
```

## 3. 考えが変わったところを書く

> 最初に目に入るものと、大きさを測る手がかりは別なんだね。前の記録も残して、その考えに改めてくれる？

もう一度 `read` で第2版まで保存されていることを確認します。

```json
{"op":"revise","fields_json":"{\"id\":\"<ID>\",\"base_revision\":2,\"thought\":\"最初に目に入るものと、大きさを測る手がかりは別だ。\"}"}
```

## 4. 最初に読んだ版を確かめる

> 「波と富士」の最初の記録から、考えがどう変わったか教えて。最初に読んだ一編も、当時の版と一致するか確かめてくれる？

ここでは経緯も知りたいので、`trace` と `read` も使います。出典の確認だけを頼まれた場合は、履歴を開かず、下の `source` に `check_only=true` を指定してください。

```json
{"op":"trace","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1}"}
```

```json
{"op":"source","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1,\"check_only\":true}"}
```

`edition_matched` が返れば、引用した版が見つかりました。`read` で第3版までの履歴を確認できます。[記録の考え方](BEHAVIOR.ja.md) · [引数の一覧](TOOLS.ja.md)
