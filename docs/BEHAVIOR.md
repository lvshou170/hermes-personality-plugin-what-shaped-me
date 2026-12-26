# What counts as evidence?

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](BEHAVIOR.zh-CN.md) · [日本語](BEHAVIOR.ja.md)

A reading receipt says the tool returned a particular local text. A journal entry records a proposed interpretation. Later evidence can change that interpretation. These are different records.

## Three questions about one action

The classifier looks at available user wording, recent history and material identifiers. It asks what prompted the turn, who chose the subject, and who requested a method. Here is what to expect if a reading actually occurred and there were no other cues.

| Input | Subject | Reading method |
| --- | --- | --- |
| 请读《把富士山画小》 · Read that title | User | User |
| 去读点东西，文章你挑。 · Pick something to read | Open | User |
| 你自己挑 · You choose | Open | Open |
| 早啊 · Good morning | No direction observed | No direction observed |
| 继续吧 · Continue | Unknown | Unknown |

A greeting alone creates no evidence. A qualifying action during ordinary conversation can count without an invitation. Missing evidence stays unknown. The classifier can miss negation, sarcasm, indirect instructions, prior context and mixed-language phrasing.

### Same readings, different counts

In each case a script reads an article in two separate sessions. The first request specifies the essay on Hokusai’s wave. The second leaves the article open but requires reading. Both prescribe the method, so its count stays at zero. The third invitation leaves the direction open. Both readings count and the practice enters `trial`.

![Terminal output from SDK TestHost showing independent session counts of 0, 0 and 2](images/screens/sdk-choices.png)

[Reproduce the test](DEVELOPMENT.md). The counts describe how the rules treat the supplied actions.

## Why two readings may count once

Two readings in session A plus a comment in session B yield at most one eligible action session. The `independent_sessions` field counts qualifying sessions with matching method evidence in the current cycle. A trial needs at least two such sessions and support. A subject marked `recurring` and a method in `trial` answer different questions.

A suggestion for the same method does not earn another vote. The SDK can offer a fixed reading cue during exploration. `mixed` or `challenges` can stop suggestions. `revise` starts a new evidence cycle while preserving prior entries. `trace` lets you inspect earlier evidence, without recreating the exact historical prompt. A legacy entry with missing attribution remains visible without retroactive credit.

[Run the four-turn example](EXAMPLES.md) · [Inspect the fields](TOOLS.md)
