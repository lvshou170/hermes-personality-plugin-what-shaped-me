# SDK 版を試す、更新する、取り外す

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](INSTALL.md) · [简体中文](INSTALL.zh-CN.md)

対象は **Hermes Agent 1.1.1 以降** です。気分パネルを使う場合は、[1.0.3 専用の手順](DESKTOP.ja.md)をご覧ください。来路専用の API キーや追加の Python パッケージは必要ありません。会話に使うモデルは Hermes 側で設定します。

## 1. いつもの環境と分ける

一人で使う新しいテスト用プロファイルを用意し、その端末で `hermes --version` と `hermes plugins list` を実行します。すでに `what-shaped-me` があれば、上書きせずにプロファイルを確認してください。

## 2. ZIP を展開する

テスト用ゲートウェイを停止します。[`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip) を展開し、中の `what-shaped-me` フォルダーを丸ごとテスト用プロファイルの `plugins/` に置きます。`plugins/what-shaped-me/plugin.yaml` があることを確かめます。

```sh
hermes plugins show what-shaped-me
```

表示が `0.1.1` なら次に進みます。初回は Hermes が実行環境をダウンロードする場合があります。

## 3. 有効にして本棚を開く

```sh
hermes plugins enable what-shaped-me
hermes plugins list
```

ゲートウェイを再起動し、テスト用プロファイルでローカルのチャットを始めます。「`what_shaped_me_read` を引数なしで呼んで、本棚を見せて」と頼み、ツールの実行結果に6編の ID と題名があるか確かめます。[日記を試す](EXAMPLES.ja.md) · [日本語に固定する](LANGUAGES.md)

## 4. 更新や取り外しのときは

更新前にバージョンを控え、ホストを止めて[日記のフォルダー](../PRIVACY.ja.md)ごとバックアップします。別のプロファイルで新版を試してください。元に戻すときは、旧版とそのときのバックアップを組にして使います。

無効にするには `hermes plugins disable what-shaped-me` を実行してホストを再起動します。削除するときは `hermes plugins remove --help` で対象を確かめ、同じテスト環境で `hermes plugins remove what-shaped-me` を実行します。日記とホストの履歴は別途確認してください。
