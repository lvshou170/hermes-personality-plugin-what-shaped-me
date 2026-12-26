# 一つの発言が日記に残るまで

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](ARCHITECTURE.md) · [简体中文](ARCHITECTURE.zh-CN.md)

SDK 版の入口は `what-shaped-me/__init__.py` です。セッションの識別情報はホストから受け取ります。ツールの引数で保存先を変えたり、自発的な行動だったと指定したりすることはできません。

1. `pre_llm_call` でローカル会話との対応や入力の欠落を確かめます。言語の切り替えだけなら、ここで確認を返します。通常は記録・参照・休止の範囲を確認して、この回の状態を用意します。
2. `what_shaped_me_read` が返した読み物の版を、同じ回の `what_shaped_me_journal` から参照できます。書き込みはまだ保留中です。
3. `post_llm_call` で空でない返事と、元の発言に対応する照合値を確かめます。実際に読まれた ID や題名も使って、選択の経緯を判定します。
4. `on_session_end` で同じ回が正常に終了したと確認できたら、対象の記録を確定します。失敗や中断の際は保留中の変更を破棄します。

| ファイル | 役割 |
| --- | --- |
| `languages.py`、`phrasing.py` | 表示言語とその場の返事の調子 |
| `choice_origin.py` | きっかけ、題材、やり方の分類 |
| `reading_room.py`、`editions.py`、`prior_editions.py` | 本棚と、以前に引用された本文 |
| `personal_history.py`、`practice.py` | SQLite への保存、更新履歴、試行の記録 |
| `source_integrity.py`、`source_audit.py` | 引用した版の確認 |
| `journal_help.py`、`journal_check.py` | 引数の説明と形式の検査 |

デスクトップ実験版は共通部分と `desktop-v1/` を組み合わせます。[ビルドの手順](DEVELOPMENT.ja.md)
