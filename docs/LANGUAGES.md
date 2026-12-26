# 人格插件-来路 · Language settings · 言語の切り替え

[简体中文](../README.zh-CN.md) · [English](../README.md) · [日本語](../README.ja.md)

| 模式 / Mode / モード | 中文 | English | 日本語 |
| --- | --- | --- | --- |
| 自动 / Auto / 自動 | `来路语言 自动` | `WSM language auto` | `来路 言語 自動` |
| 中文 | `来路语言 中文` | `WSM language zh` | `来路 言語 中国語` |
| English | `来路语言 英语` | `WSM language en` | `来路 言語 英語` |
| 日本語 | `来路语言 日语` | `WSM language ja` | `来路 言語 日本語` |

## 人格插件-来路 · 中文

也可以单独发 `来路，切回中文。`。六篇短文按各自的语言重新构思，题名、切入点和结尾的提问都可能不同。比如写北斋的那篇，中文先写扑过来的浪头，英语借电影海报上的主角打比方，日语先让你想想富士山在哪儿。

聊天时可以试试“这篇短文，随便聊聊呗”，再换成“麻烦您点评一下这篇短文”。来路根据这句话的语气给模型一条简短的表达建议。它只管这一次的说法，不会把口气记成你的长期偏好，也不会代替你作判断。

在 Hermes 的本机单人对话里，**单独发送**上表中一个指令。不加引号，不跟其他要求。SDK 版和桌面实验版都支持。桌面版也能在心情面板右上角切换。切换后从下一轮开始使用新设置，已开始的工具调用沿用原语言。独立的切换指令由来路直接确认，无需模型生成回复，也不创建日记。

- 默认自动识别当前消息。假名通常判为日语，汉字通常判为中文，英语为主的句子按英文处理。数字、链接和不确定的短句可能沿用上一轮，初始回退为中文。纯汉字日语或混写有歧义时请手动指定。
- 手动选择只在本会话、当前插件进程内有效。语言缓存最多保存 512 个会话，重启或缓存淘汰后恢复自动。切回自动会使用最近识别出的语言。选择语言不会修改 Hermes 的全局设置或强制模型用指定语言回复。
- 可以试试“请列出六篇内置短文，再读 way_wave”。切换语言后再读，文章编号相同，各语言版本有独立的正文摘要。用日记的 `source` 核对旧引用时会取回原版。手记、草稿、自定义资料和已写日记保留原文。工具名、参数、枚举和错误码保持稳定。
- “这轮不要记录。”和“这轮不要回忆。”分别限制写入与回看。两者都需要时可一起说。三种语言的限制同时检查，和显示语言分开。规则可能误判引语、否定和间接表达。插件无法控制宿主日志或模型服务。请勿用敏感信息测试。

## A Personality Plugin for Hermes Agent — What Shaped Me

You can also send `Switch What Shaped Me to Japanese.` on its own. The six essays share their sources across languages. The opening image and the question it raises can change from one language to another. The English piece on Hokusai imagines the print as a movie poster. Who gets top billing?

Try “Hey, what’s your take on this essay?” and then “Could you please discuss this essay for a meeting?” When the wording gives a clear cue, the plugin can suggest a tone for this reply. The model chooses the words. A change in tone leaves journal permissions and lasting preferences alone.

Send one command from the table as a **standalone local chat message**, without quotes. Both builds accept any column. Desktop also has a selector in the upper right of the mood panel. New turns use the selected mode. A standalone command returns a local confirmation before inference and creates no journal entry.

- Auto uses the current message. Kana usually signals Japanese, Han characters usually signal Chinese and predominantly English sentences select English. Ambiguous text can keep the last language. The initial fallback is Chinese. For mixed text or Japanese written entirely in kanji, pick a mode explicitly.
- A manual setting lasts for this session in the current plugin process. The cache holds up to 512 sessions. Restarting or eviction resets it to auto. Returning to auto uses the last detected language. The selection does not control Hermes settings or a model's reply language.
- Try “List the six built-in essays and read way_wave.” Switch languages and repeat. Each edition has its own text hash. The journal's `source` operation retrieves the cited edition. Existing entries, drafts, notes and custom material keep their original wording. Tool names, arguments, enum values and error codes remain stable.
- “Do not record this turn.” limits writing. “Don't read my old journal entries.” limits recall. You can combine them. Both checks run across languages independently of display settings. Rules can misinterpret quotes, negation and indirect requests. Host logs and provider processing remain outside the plugin. Use fictional data.

## Hermes Agent の個性をたどるプラグイン「来路」

`来路、日本語でお願いします。` の一言でも切り替えられます。本棚の6編は、同じ資料をもとに、言葉ごとに書き起こしました。北斎の絵なら、日本語版は「さて、富士山はどの辺にあったっけ」と山を探すところから始まります。

「ねえ、この短文、どう思う？」と「この短文のご感想をお聞かせいただけますか」では、返事の調子も少し変わります。来路がその場の言い回しに合わせてヒントを添え、実際の言葉はモデルが選びます。口調が変わっても、日記の読み書きの制限や長期の設定には影響しません。

お使いの端末で一人用のチャットを開きます。上の表からコマンドを選び、引用符を付けずに**その一行だけ**送ってください。両方の版で使えます。デスクトップ版では気分パネルの右上からも変更できます。新しい設定は次のターンから有効です。切り替えの指示にはモデルを呼び出さずに来路が直接応答し、日記にも記録しません。

- 自動判定では、かなのある文は主に日本語、漢字中心の文は主に中国語、英単語中心の文は英語として扱います。判定が難しいときは直前の言語を引き継ぐことがあります。初期値は中国語です。漢字だけの日本語や複数言語が混じる文では手動設定も使えます。
- 手動設定は実行中のプラグイン内で会話ごとに記憶します。最大512件のキャッシュから外れた場合や再起動後は自動に戻ります。自動に切り替えると最近判定した言語を使います。Hermes 全体の言語設定は変更せず、モデルの返答言語も固定しません。
- 「内蔵の短文6編の一覧を見せて、way_wave を読んでください」と頼み、言語を変更してもう一度試してください。本文のハッシュは版ごとに異なります。日記の `source` は引用時の版を開きます。過去の日記、手記、原稿、追加資料の本文はそのままです。ツール名、引数、列挙値、エラーコードは共通です。
- 「今回は記録しないでください。」で書き込みを、「過去の日記を読まないでください。」で過去の参照を制限します。両方を一緒に指定できます。表示言語にかかわらず3言語の制限を調べます。引用・否定・遠回しな表現は誤判定の可能性があります。ホストのログやモデル提供元の処理は制御できません。架空のデータでお試しください。

## 桌面实验版 · Desktop · デスクトップ版

| 用途 / Action / 操作 | 中文 | English | 日本語 |
| --- | --- | --- | --- |
| 更改长期偏好 / Change a preference / 長期設定の変更 | 以后工作时，改为先列计划 | From now on, for work, switch to outlining first. | 今後、仕事では先に計画を立てるように変更して |
| 反馈 / Feedback / フィードバック | 成长反馈：工作我喜欢先试再说 | Growth feedback: work: I prefer testing first. | 成長フィードバック：仕事では先に試すのを希望します。 |

长期反馈只匹配独立的固定表达，需启用相关功能并通过宿主的完成核验。<br>
Long-term feedback requires a supported standalone phrase, enabled features and host completion checks.<br>
長期的な希望は対応する定型文を単独で送った場合に限り、機能の有効化とホストの完了確認を経て処理されます。

模拟数据 · Synthetic data · 架空のデータ

| 中文 | English | 日本語 |
| --- | --- | --- |
| ![此刻](images/screens/now-zh.png) | ![Now](images/screens/now-en.png) | ![今](images/screens/now-ja.png) |

[两版运行截图](SCREENSHOTS.zh-CN.md) · [Screenshots of both builds](SCREENSHOTS.md) · [両方の版の画面例](SCREENSHOTS.ja.md)
