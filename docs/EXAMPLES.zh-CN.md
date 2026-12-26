# 一篇短文，两次判断

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](EXAMPLES.md) · [日本語](EXAMPLES.ja.md)

请在空白的本机测试配置里使用 SDK 版。普通用户只需把每一段引用中的话发给助手。下面的 JSON 是给开发者核对的**工具参数**，请将占位符换成实际返回值。示例假定这是一个新话题，中途没有别人改写。四轮请分开发送。

## 第一轮，先读再记

> 读读 way_wave，把第一眼看到的东西记在“浪和山”这条新日记里。我先注意到了浪。顺手把这次读到的原文也引上。

先调用 `what_shaped_me_read`。

```json
{"article":"way_wave"}
```

把返回的 `source_ref` 填到 `<REF>`。后面的示例均调用 `what_shaped_me_journal`。

```json
{"op":"start","fields_json":"{\"category\":\"interest\",\"title\":\"浪和山\",\"thought\":\"最先抓住我目光的是浪。\",\"source_ref\":\"<REF>\"}"}
```

保存返回的 `result.id`，下文用 `<ID>` 表示。待保存的结果需要等本轮正常结束。没有返回凭证时不要自己编造。

## 第二轮，提出反例

> 翻到“浪和山”的最新一页。补充一个反例，远处很小的富士山也能让整幅画面稳定下来。

```json
{"op":"read","fields_json":"{\"id\":\"<ID>\"}"}
```

先确认 `result.revision` 为 1。如果版本不同，按实测值重新判断这条改动是否仍然合适。

```json
{"op":"revisit","fields_json":"{\"id\":\"<ID>\",\"base_revision\":1,\"effect\":\"challenges\",\"thought\":\"远处的富士山那么小，却能稳住整幅画。\"}"}
```

## 第三轮，改写判断

> 再读一遍“浪和山”。我想把看法改成“画得最大和最引人注意是两回事”。第一回的记录也留着。

再次读取，确认当前版本为 2 后再提出一项修改。

```json
{"op":"revise","fields_json":"{\"id\":\"<ID>\",\"base_revision\":2,\"thought\":\"画得最大和最引人注意是两回事。\"}"}
```

## 第四轮，核对当初的依据

> 翻翻“浪和山”的三次记录，看看最早那句话有什么依据。再帮我核对一下，第一版引用的文章还对得上吗？

这次想看改判经过，所以会用到 `trace` 和 `read`。如果只想核对出处，单独使用下面的 `source`，保留 `check_only=true`，跳过查看日记历史的步骤。

```json
{"op":"trace","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1}"}
```

```json
{"op":"source","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1,\"check_only\":true}"}
```

再次调用 `read`。在干净的测试中，当前版本应为 3，三条记录都还在。这个例子展示了改判过程。仅建立兴趣话题不会开启做法试用。

**可选的隐私检查**　另开一轮，明确说“这轮不要记录。”并让它打开一篇短文。限制被识别时，结果里不应有 `source_ref`。宿主仍然可能保存聊天历史。[判断规则](BEHAVIOR.zh-CN.md) · [工具说明](TOOLS.zh-CN.md)
