# 思ったように動かないときは

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](TROUBLESHOOTING.md) · [简体中文](TROUBLESHOOTING.zh-CN.md)

## 最初に確かめること

- 本棚が出ないときは、使っているプロファイルとプラグインのバージョン、実際のツール呼び出しを確認します。返事だけでは、ツールを使ったかどうか判断できません。
- 気分パネルは [1.0.3 のデスクトップ実験版](DESKTOP.ja.md)でのみ使えます。画面下のステータスバーを確認してください。SDK 版とは保存先が違い、自動移行はありません。
- 日本語で話しかけても表示が変わらないときは、`来路 言語 日本語` とだけ送ります。漢字だけの文は中国語と判定される場合があります。モデルの返事まで日本語に固定する設定ではありません。

## ツールの結果にエラーが出たら

| 表示 | 確認すること |
| --- | --- |
| `local_turn_required` | テスト用プロファイルで新しいローカル会話を始めます。 |
| `article_unavailable` | 一覧を開き直して `way_wave` などの ID を確かめます。 |
| `invalid_fields` | `op` と `fields_json` を分け、`help` で引数を確認します。 |
| `missing_receipt` | 記録が許可されている場合に限り、同じ回で読み直して新しい `source_ref` を使います。 |
| `not_recording_this_turn`、`not_recalling_this_turn`、`summary_only` | 指定した範囲を守り、制限された操作は行いません。 |
| `one_entry_per_turn` | 次の回で日記を開き、保存の結果を確かめます。 |
| `stale_revision`、`stale_page` | 最新版を読み直すか、最初と同じ条件で一覧を開き直します。 |
| `source_unavailable` | 引用した版を確認できません。別の本文で代用しないでください。 |
| `pending_completion` のまま | 中断や同時更新、別プロファイルの可能性があります。再試行の前に `list` を確認します。 |
| `journal_unavailable` | 保存先の権限と空き容量を確認し、データベースや関連ファイルは手で編集せず保管します。 |

[問い合わせ](../SUPPORT.ja.md) · [非公開で報告する](../SECURITY.ja.md)
