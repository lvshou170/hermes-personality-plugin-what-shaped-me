# 一篇短文，两次判断

[English](EXAMPLES.md) · [项目首页](../README.zh-CN.md) · [文档目录](INDEX.zh-CN.md)

请在空白的本机测试配置里使用 SDK 版。普通用户只需把每一段引用中的话发给助手。下面的 JSON 是给开发者核对的**工具参数**，请将占位符换成实际返回值。示例假定这是一个新话题，中途没有别人改写。四轮请分开发送。

## 第一轮，先读再记

> 打开 way_wave。在同一轮新建一个叫 Wave 的兴趣话题，先记下“浪占据了画面的中心”，引用这次阅读的凭证。

先调用 `what_shaped_me_read`。

```json
{"article":"way_wave"}
```

把返回的 `source_ref` 填到 `<REF>`。后面的示例均调用 `what_shaped_me_journal`。

```json
{"op":"start","fields_json":"{\"category\":\"interest\",\"title\":\"Wave\",\"thought\":\"The wave dominates.\",\"source_ref\":\"<REF>\"}"}
```

保存返回的 `result.id`，下文用 `<ID>` 表示。待保存的结果需要等本轮正常结束。没有返回凭证时不要自己编造。

## 第二轮，提出反例

> 找到 Wave 并读出最新版。补充一个反例，远处很小的富士山也能让整幅画面稳定下来。

```json
{"op":"read","fields_json":"{\"id\":\"<ID>\"}"}
```

先确认 `result.revision` 为 1。如果版本不同，按实测值重新判断这条改动是否仍然合适。

```json
{"op":"revisit","fields_json":"{\"id\":\"<ID>\",\"base_revision\":1,\"effect\":\"challenges\",\"thought\":\"The small mountain anchors the scene.\"}"}
```

## 第三轮，改写判断

> 重新读取 Wave，把判断修订成“画面中物体的大小和它吸引注意力的程度可能不同”。保留旧证据。

再次读取，确认当前版本为 2 后再提出一项修改。

```json
{"op":"revise","fields_json":"{\"id\":\"<ID>\",\"base_revision\":2,\"thought\":\"Scale and attention can differ.\"}"}
```

## 第四轮，核对当初的依据

> 回到第一版，核验那次引用的短文，先不返回正文。

```json
{"op":"trace","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1}"}
```

```json
{"op":"source","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1,\"check_only\":true}"}
```

再次调用 `read`。在干净的测试中，当前版本应为 3，三条记录都还在。这个例子展示了改判过程。仅建立兴趣话题不会开启做法试用。

**可选的隐私检查**　另开一轮，明确说“这轮不要记录。”并让它打开一篇短文。限制被识别时，结果里不应有 `source_ref`。宿主仍然可能保存聊天历史。[判断规则](BEHAVIOR.zh-CN.md) · [工具说明](TOOLS.zh-CN.md)
