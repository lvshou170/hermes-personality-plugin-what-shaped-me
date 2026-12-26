# デスクトップ実験版で気分パネルを開く

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](DESKTOP.md) · [简体中文](DESKTOP.zh-CN.md)

**Hermes Agent 1.0.3 専用**です。Windows で検証しました。デスクトップ側の内部機能を利用するため、ほかのバージョンでは動作を保証できません。カタログへの申請を予定している [SDK 版](INSTALL.ja.md)にはパネルがありません。

![気分パネルの「今」「これまで」「振り返り」](images/screens/desktop-panels-ja.png)

左から「今」「これまで」「振り返り」です。右端の 1 と 2 は同じ記録の版を表します。画面下のステータスバーから開き、右上で言語を選べます。数値はプラグインが記録した状態の目安です。利用者の気持ちを測定する機能はありません。[「成長」を含む4つのタブを見る](SCREENSHOTS.ja.md)

テスト用のプロファイルで7回やりとりし、ホストからの応答を隔離したブラウザーで実際のパネルに表示しました。スクロールが必要な部分も含めて撮影しています。普段は一度に一つのタブが開きます。撮影には架空の会話を使い、外部のモデルには接続していません。

## テスト用プロファイルを用意する

1. [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip) を展開し、`example-profile/` を開きます。ソースから作る場合は、プロジェクト直下で `python -IB -X utf8 tools/build_desktop.py` を実行します。出力先は `dist/example-profile/` です。`desktop-v1/` だけをコピーすると共通モジュールが足りません。
2. テスト用ゲートウェイを止めます。`config.yaml` を確認し、サンプルの中身を空のテスト用プロファイルに置きます。既存のファイルがある場合は作業を止めてください。モデルの接続先や認証情報は同梱していません。
3. `plugins/behavior_layer/plugin.yaml` があり、有効なプラグインに `behavior_layer`、CLI のツールセットに `evolution` が含まれるか確認します。
4. テスト用ホストを再起動し、ローカルで一人用の会話を開きます。`persona_experience` で本棚を、`persona_journal` で日記を確認できます。

| フォルダー | 内容 |
| --- | --- |
| `openchoice/` | 手記、立場、下書きの扱い |
| `behavior/` | 動作設定とパネルの状態 |
| `composition/` | 表示設定、本棚と架空の資料 |
| `evolution/` | フィードバックと試行中の設定 |

## 使い終わったら

テスト用プロファイルで `behavior_layer` を無効にしてゲートウェイを止めます。プロファイルには非公開の記録が残るので、丸ごと共有しないでください。SDK 版への自動移行はありません。[保存先](../PRIVACY.ja.md) · [困ったとき](TROUBLESHOOTING.ja.md)
