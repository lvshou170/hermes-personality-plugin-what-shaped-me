# 一轮对话怎样写进日记

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](ARCHITECTURE.md) · [日本語](ARCHITECTURE.ja.md)

公开的 SDK 包位于 `what-shaped-me/`。会话身份由宿主提供。工具参数不能指定数据目录，也不能自行声明一次行为是否独立。

```text
turn.before_start  -> pre_llm_call   -> begin
what_shaped_me_read -> receipt
what_shaped_me_journal -> pending entry
turn.reply_ready   -> post_llm_call  -> reply
turn.end           -> on_session_end -> finish
```

1. **开始。** 适配器核实本机会话绑定和输入完整性，判断查阅、写入、回忆与暂放的范围。符合条件的探索场景可收到固定提示。待处理状态按数据目录和会话区分，另存本轮标识。缓存最多保留 128 个活动项。
2. **阅读与提议。** 临时凭证对应一版具体正文。日记提议可关联该凭证。重复写入会被拒绝。SDK 书架含六篇离线短文。
3. **核对。** 回复需要非空，用户原消息的指纹需要一致。此时规则还能把当轮要求与实际读过的篇名和编号比较。
4. **结算。** 只有相符且成功结束的事件才会提交合格的操作、引用、提示和日记记录。失败或中断会放弃待写内容。缺少结束事件时不能确认写入。

## 阅读源码的顺序

| `what-shaped-me/` 下的文件 | 职责 |
| --- | --- |
| `__init__.py` | SDK 生命周期、两个工具和本机会话检查 |
| `choice_origin.py` | 触发情境、选题和做法的归属 |
| `languages.py`, `phrasing.py` | 会话语言和单轮语气建议，不改变权限 |
| `editions.py`, `prior_editions.py` | 英日语现行短文和旧引用所需的原稿 |
| `reading_room.py` | 短文正文、参考链接和版本摘要 |
| `personal_history.py` | 参数检查、SQLite 事务和修订记录 |
| `practice.py` | 证据匹配、试用状态和固定做法提示 |
| `source_integrity.py`、`source_audit.py` | 原文核验和分页审查 |
| `journal_help.py`、`journal_check.py` | 操作表单和字段诊断 |

1.0.3 版共用核心模块，另从 `desktop-v1/` 加入专用入口与宿主适配器。它的权限范围更广，结算逻辑也不同。SDK 包不含桌面渲染代码。[数据存储](../PRIVACY.zh-CN.md) · [构建与验证](DEVELOPMENT.zh-CN.md)
