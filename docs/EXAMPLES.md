# One reading, two judgments

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](EXAMPLES.zh-CN.md) · [日本語](EXAMPLES.ja.md)

This walkthrough uses the SDK tools in a fresh local profile. You can copy the prompts into a conversation. The JSON blocks are **tool arguments for developers**. They assume a new topic with no intervening changes. Substitute the actual receipt and topic ID. Keep the four turns separate.

## 1. Read and make a claim

> Open way_wave. In the same turn, start an interest called Wave. Record the idea that the wave dominates and cite the current reading.

Call `what_shaped_me_read` first.

```json
{"article":"way_wave"}
```

Copy its `source_ref` into `<REF>`. Call `what_shaped_me_journal` for every remaining block in this example.

```json
{"op":"start","fields_json":"{\"category\":\"interest\",\"title\":\"Wave\",\"thought\":\"The wave dominates.\",\"source_ref\":\"<REF>\"}"}
```

Save `result.id` as `<ID>`. A pending result waits for normal completion. If no receipt is available, do not manufacture one.

## 2. Add a counterexample

> Find Wave. Read the latest entry. Add a counterexample about the small mountain anchoring the scene.

```json
{"op":"read","fields_json":"{\"id\":\"<ID>\"}"}
```

Check that `result.revision` is 1. Use the returned number if your journal differs and reassess whether the change still makes sense.

```json
{"op":"revisit","fields_json":"{\"id\":\"<ID>\",\"base_revision\":1,\"effect\":\"challenges\",\"thought\":\"The small mountain anchors the scene.\"}"}
```

## 3. Revise the judgment

> Read Wave again. Revise the judgment to “Scale and attention can differ.” Keep the earlier evidence.

Repeat the read. With revision 2 confirmed, propose one change.

```json
{"op":"revise","fields_json":"{\"id\":\"<ID>\",\"base_revision\":2,\"thought\":\"Scale and attention can differ.\"}"}
```

## 4. Check the earlier evidence

> Show me how the journal entry changed across all three revisions. What was the first impression based on? Check that the original citation still matches.

Here you asked to see the history, so use `trace` and `read` as well as `source`. If you only want the citation checked, use `source` with `check_only=true` and leave out the history calls.

```json
{"op":"trace","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1}"}
```

```json
{"op":"source","fields_json":"{\"id\":\"<ID>\",\"entry_revision\":1,\"check_only\":true}"}
```

Use `read` again. In a clean run, revision 3 is current and all three entries remain. This example illustrates a changed view. An interest alone does not enable a method trial.

**Optional privacy check** — In another turn, use the exact sentence “Do not record this turn.” and ask to open an essay. When the restriction is recognized, there should be no `source_ref`. The host can still retain its chat history. [Rules](BEHAVIOR.md) · [Tool reference](TOOLS.md)
