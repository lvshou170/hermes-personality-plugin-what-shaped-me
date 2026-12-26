# 手元でビルドして確かめる

[Hermes Agent の個性をたどるプラグイン「来路」](../README.ja.md) · [日本語ガイド](INDEX.ja.md) · [English](DEVELOPMENT.md) · [简体中文](DEVELOPMENT.zh-CN.md)

ソース一式を展開し、`tools/` があるディレクトリで作業します。普段のプロファイル、会話の書き出し、認証情報は持ち込まないでください。

## 何を確かめたいですか？

```sh
python -IB -X utf8 tools/check.py
python -B -X utf8 tests/test_sdk.py
hermes plugins manifest ./what-shaped-me --check
hermes plugins validate ./what-shaped-me --require-sdk --install-deps
```

1. 1行目は SQLite が使える Python 3.11 以降で実行します。5件の例を表示し、一時フォルダーで60件のテストを行います。モデルやアカウントは不要です。
2. 2行目には Hermes 1.1.1 の `hermes_sdk` を読み込める環境が必要です。TestHost で15件のテストを行います。
3. 後半2行は、隔離したテスト環境で Hermes CLI を使います。検査中にプラグインのコードが読み込まれます。`--install-deps` は通信を伴う場合があるため、信頼できるソースで実行してください。

## 例を再現する

```sh
python -B -X utf8 tools/demo.py journal --lang ja --color
python -B -X utf8 tools/demo.py choices --lang ja --color
```

デモの言語は `--lang ja`、`--lang zh`、`--lang en`（既定）で選べます。選択の経緯や段階には各言語の表示名を使い、回数と出典の照合結果はプラグインの戻り値を表示します。 [画面例](SCREENSHOTS.ja.md)

上の例では日記の3つの版と最初の出典を確認します。下の例では同じ行動でも依頼のしかたによって数え方が変わります。入力と操作はスクリプトで指定し、結果は TestHost 上のプラグインから取得します。

## デスクトップ実験版

新しい出力先で `python -IB -X utf8 tools/build_desktop.py` を実行し、[専用の手順](DESKTOP.ja.md)に進みます。パネルの元ファイルは `tools/panel.jsx` です。esbuild 0.28.2 を用意した Desktop のパスを指定して `node tools/build_panel.cjs "/absolute/path/to/apps/desktop" --check` で照合できます。再生成する場合だけ `--check` を外します。

## 検証の範囲

Windows で SDK 1.1.1 と 1.0.3 のテスト用ホストを使いました。デスクトップ版は実際のツール登録を使い、会話の受け入れと終了を模擬して541回のやりとり、1,314回の操作を確認しました。両版とも架空の話題で実際のモデルと3言語で会話しました。ふだん使うデスクトップ環境や公開カタログからのインストールは検証対象外です。
