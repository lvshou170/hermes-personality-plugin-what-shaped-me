# Hermes Agent の個性をたどるプラグイン「来路」

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語ガイド](docs/INDEX.ja.md) · [言語の切り替え](docs/LANGUAGES.md) · [画面例](docs/SCREENSHOTS.ja.md)

![Hermes Agent の個性をたどるプラグイン「来路」。あの一編を選んだのは誰だった？　山あいの道を歩く旅人。](docs/images/banner-ja.png)

**来路（What Shaped Me）**　[V0.1.1](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/tag/V0.1.1) · [チェックサム](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/SHA256SUMS.txt)

「また北斎？　よっぽどあの波が好きなんだね」

そう言ってから、ふと思い出す。前にあの一編を選んだのは、こちらだったかもしれない。じゃあ、その前はどうだっただろう。

来路は、Hermes Agent が何に興味を持ち、どう考えを変えたかを、日記からたどれるパーソナリティプラグインです。「何か読んで」と声をかけたのは誰か。どの一編にするかは誰が決めたのか。あとで読み返すと、その違いが見えてきます。

## まずは、いつもの調子で

「ちょっと聞いてよ。今日、部長との電話、うっかり『じゃあね』で切っちゃってさ」

こんな雑談から始めてみてください。話し方に合わせて、来路が返事の調子をそっと提案することがあります。どんな言葉で返すかはモデル次第です。

## お使いの環境に合わせて選んでください

| Hermes Agent | ファイル | できること |
| --- | --- | --- |
| 1.1.1 以降 | [SDK 版](docs/INSTALL.ja.md) · [`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip) | 本棚の6編を読む、日記に書き足す、引用した版を確かめる。パネルはありません。 |
| デスクトップ版 1.0.3 | [デスクトップ実験版](docs/DESKTOP.ja.md) · [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip) | 気分パネル、手記、下書き、フィードバックも試せます。 |
| 開発・検証用 | [ソース一式](docs/DEVELOPMENT.ja.md) · [`what-shaped-me-V0.1.1-source.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-source.zip) | 両方のソース、ガイド、デモ、テストを収録しています。 |

Windows で SDK 1.1.1 とデスクトップ版 1.0.3 を使って検証しました。普段の環境とは別に、一人で使うテスト用プロファイルをご用意ください。

## あのとき読んだのは、どの一編？

日本語は自動で判別します。日本語に固定するなら、`来路、日本語でお願いします。` とだけ送ってください。`来路 言語 自動` で自動判定に戻せます。

> 本棚の way_wave を読んで、最初に目に留まったところを日記に書いてくれる？　あとで同じ文章を読み返せるように、出典も添えてね。

日本語版の題は「富士山は、あとから見えてくる」。次のやりとりで日記を開き、最初の印象を確かめてみましょう。[4回のやりとりを試す](docs/EXAMPLES.ja.md) · [選んだのは誰？](docs/BEHAVIOR.ja.md)

![日記の3つの版と初版の出典を確かめた結果](docs/images/screens/sdk-journal-ja.png)

最初は波に目を奪われた。ところが、小さな富士山があるからこそ、波の大きさがわかる。見方が変わっても、最初の記録は残ります。緑色の `edition_matched` は、初版の出典が当時の文章と一致したことを示します。

端末の画面は Hermes SDK 1.1.1 の TestHost で[デモ](docs/DEVELOPMENT.ja.md)を実行したものです。発言や感想、操作はあらかじめ用意し、プラグインが返した結果に日本語の見出しを付けています。

<details>
<summary>1.0.3 用デスクトップ実験版の気分パネルを見る</summary>

![気分パネルの「今」「これまで」「振り返り」](docs/images/screens/desktop-panels-ja.png)

[SDK 版の日記とデスクトップ実験版の気分パネル](docs/SCREENSHOTS.ja.md)

</details>

## 日記を使う前に

同じプロファイルの会話で日記を共有します。日記は暗号化されません。「今回は記録しないでください」と「過去の日記を読まないでください」は別のお願いです。言い回しによっては正しく判別できないことがあります。Hermes がツールの結果をモデルの提供元に送る場合もあります。大切な情報を扱うときはプラグインを無効にし、ゲートウェイを再起動してください。

[保存先と削除](PRIVACY.ja.md) · [本棚と出典](docs/SOURCES.ja.md) · [よくある質問](docs/TROUBLESHOOTING.ja.md) · [変更履歴](CHANGELOG.ja.md) · [制作と AI の利用](NOTICE.ja.md) · [MIT](LICENSE)
