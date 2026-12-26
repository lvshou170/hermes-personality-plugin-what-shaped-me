# 常见故障与已知限制

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](TROUBLESHOOTING.md) · [日本語](TROUBLESHOOTING.ja.md)

先在遇到问题的**测试配置**里运行 `hermes --version` 和 `hermes plugins list`，记下插件版本和一个错误码。复现时请换成虚构文字。

| 现象 | 先检查什么 |
| --- | --- |
| 安装时找不到插件 | 安装网址需带 `#what-shaped-me` 才能定位子目录。仅用商城简称安装，需要等收录并刷新目录。 |
| 找不到心情面板 | SDK 版没有界面。[1.0.3 桌面适配器](DESKTOP.zh-CN.md)的面板在状态栏。 |
| `local_turn_required` 或工具不可用 | 新开绑定本机的 GUI、TUI 或 CLI 对话。检查当前配置，避开消息平台、定时任务、分支会话、委派子任务和多人查看。 |
| `article_unavailable` | 重新列出短文并传入准确的编号，例如 `way_wave`。 |
| `invalid_fields` | `fields_json` 必须是 JSON 对象编码后的字符串，`op` 单独传入。可先调用 `help`。 |
| `missing_receipt` | 同一轮重新读取短文。允许记录时只用本轮的 `source_ref`。 |
| `not_recording_this_turn`、`not_recalling_this_turn` 或 `summary_only` | 遵守当前限制。用户只要摘要或要求保护隐私时，后续调用也可能受限。 |
| `one_entry_per_turn` | 先结束本轮。下一轮先核实保存结果，再提出修改。 |
| `stale_revision` 或 `stale_page` | 重新读取并核对当前版本，或用原筛选条件重新开始翻页。 |
| `source_unavailable` | 检查关联版本和现有材料。此时不能声称原文已核验。 |
| 返回 `pending_completion`，后来没看到记录 | 可能遇到中断、失败、原消息变化、并发修改或切换配置。重试前先用 `list` 确认。 |
| `journal_unavailable` | 检查本机存储权限和可用空间。保留数据库及配套文件，不要手工改库。 |

## 已知限制

发布测试使用 Windows 和模拟本机会话。宿主或模型可能跳过工具。六篇内置短文支持中、英、日三种语言，归因依赖规则，换一种语言可能得到不同结果。两种适配器分别存储，不会自动导入对方的数据。外部网页更新不会改变本地阅读回执。

[一般求助](../SUPPORT.zh-CN.md) · [私下报告安全问题](../SECURITY.zh-CN.md)
