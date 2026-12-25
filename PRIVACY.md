# Data handling · 数据与隐私

## SDK plugin

Use one local user per Hermes profile. Conversations in the same profile share a journal. The local-session checks cannot distinguish people using the same account or prevent another local process with filesystem access from reading the journal.

- At turn start, What Shaped Me processes the user message and available history to classify direction, recall restrictions and recording refusals. A message fingerprint and pending proposals may remain in memory until the turn ends, is replaced, or its bounded cache entry is evicted.
- Reading a card can store a receipt even without a written journal entry. A journal operation may save a title, free text, decisions, revision history, timestamps, reading references, labels and hashed session or turn keys. Free text may contain information from the conversation. Attribution itself stores labels. The plugin does not automatically copy full chats into the journal.
- A successful matching end event is required for staged changes. Opening a list is different from reading a card. When exploration and prior evidence allow a suggestion, the plugin can add fixed method guidance to model context and record the offer.
- Storage is `journal/personal-history-v1.sqlite` under the profile's `ctx.services.data_dir` for What Shaped Me. This is ordinary SQLite without application-level encryption. Entries persist until removed. Withdrawing a judgment, revising it, disabling the plugin or uninstalling it should not be relied on to erase data.
- The SDK plugin needs no credentials or external APIs, has no telemetry, launches no commands or background tasks and performs no downloads. The host may send messages, tool results and instructions to model providers and save history independently. Follow the host and provider policies.

## Control and removal

“这轮不要记录” asks the plugin to skip recording this turn. “这轮不要回忆” asks it to avoid prior journal recall. These are separate, wording-sensitive controls. They do not control Hermes logs. For sensitive work, disable the plugin and restart the corresponding gateway before sending text.

To remove local plugin data, stop the host, confirm the active test profile and the plugin's own data directory, then move its `journal` folder, including SQLite sidecars, to private storage. Verify the result before permanently removing that copy. Check backups, chat history and provider retention separately. Do not erase a shared profile or the host database.

## Desktop research adapter

The opt-in v1.0.3 build has a wider scope. It uses private host session interfaces and profile-local settings, drafts, notes, material, behaviour state, panel state and feedback in `openchoice/`, `composition/`, `behavior/` and `evolution/`. The test profile enables these features. Its renderer runs in the desktop app. Keep the entire profile separate. Use only synthetic content.

## 中文摘要

同一配置中的会话共用一本日记。打开短文即可能留下阅读回执。写入的题名、感想、版本、时间、来源和行为标签会保存在本机 SQLite 中，应用没有单独加密。归因模块仅保存分类结果，模型写入的感想仍可能复述你的话。工具输出也可能随 Hermes 会话传给你配置的模型服务商。

“这轮不要记录”限制写入，“这轮不要回忆”限制回看，两者分别生效。自然语言识别可能出错。涉及敏感内容时请先停用并重启。修订、撤回和卸载都不会保证抹除历史。清理时关闭宿主，核实当前测试配置，在插件数据目录内找到 `journal/personal-history-v1.sqlite`，先单独移走整个 journal 文件夹及配套文件，确认无误再处理备份。桌面实验版另外使用四个配置目录，请单独保管测试档案。
