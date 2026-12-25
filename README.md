# What Shaped Me · 来路

**A personality plugin for Hermes Agent** · [简体中文](README.zh-CN.md) · [Privacy](PRIVACY.md) · [Sources](docs/SOURCES.md) · [Changes](CHANGELOG.md) · [MIT](LICENSE)

**Every change of mind has a story.**

“Read something,” you tell Hermes. “You pick the article.”

A few days later, Hermes writes, “I seem to enjoy seeking out articles on my own.” A look back at the journal reveals a small but telling detail. You suggested reading. Hermes chose the article.

*What Shaped Me* records those choices separately. Across conversations, Hermes can revisit what it read, trace a judgment back to its source, and explain what changed its mind. The original entry stays on the page.

**V0.1.0** is the first public release. The project is experimental. Use a disposable local profile with a single user. The six essays, most prompts and scope detection are Chinese-first. This project makes no claims about inner experience or intent.

## Try the distinction in a minute

From a source checkout, run `python -IB -X utf8 tools/check.py` using Python 3.11+ with SQLite. This offline demo needs no Hermes account. It prints the initiating context, topic and reading method for five messages and runs 41 regression tests in temporary storage.

| If a reading actually happens after… | Choice of topic | Choice of method |
| --- | --- | --- |
| “请读《把富士山画小》” — read this title | User specified | User specified |
| “去读点东西，文章你挑。” — read something of your choice | Open | User specified |
| “去探索，方向随你” — explore freely | Open | Open |
| “早啊” — good morning | No direction detected | No direction detected |
| “继续吧” — continue | Unclear | Unclear |

Labels are evidence about wording. A conversation can qualify without a special invitation. The compatibility field `independent_sessions` counts distinct eligible sessions with matching actions in a method cycle. A method trial also needs support. A recorded suggestion does not reinforce itself. See [the counting rules](docs/BEHAVIOR.md).

## Install the SDK plugin

For **Hermes Agent ≥1.1.1**, tested with the official 1.1.1 SDK on Windows. Use a clean test profile. The commands below install the public default branch after publication. To install this exact version, use the command with the full 40-character commit from its GitHub Release. Review the source and any installer warnings before enabling it.

```sh
hermes plugins install "https://github.com/lvshou170/what-shaped-me#what-shaped-me" --no-enable
hermes plugins enable what-shaped-me
```

Restart that test session or its gateway. Use a locally bound GUI, TUI or CLI conversation. Messaging, cron, delegated tasks and shared sessions are out of scope. If the tools cannot establish local context, they refuse the call. This is a source installation. A catalog listing requires separate review.

1. Ask `请调用 what_shaped_me_read 列出篇目，然后打开 way_wave，只说一个你想追问的问题。` A reading may leave a receipt. No external page opens.
2. To link a thought, ask for a **new read and a journal start in the same turn**. The model should pass the returned `source_ref` in `fields_json`. Only one journal mutation is accepted per turn. A pending result is provisional.
3. In a later turn, call `what_shaped_me_journal` with `op=list` and then `op=read` for the returned ID. Check `revision` before a `revisit` or `revise`. Use `op=help` and `fields_json='{"about":"start"}'` for exact examples.

## What runs

| Entry | Scope |
| --- | --- |
| [what-shaped-me/](what-shaped-me/) | Public SDK, two tools and three hooks. Six bundled essays, citations, revisable journal and reading-method evidence. No UI. |
| [desktop-v1/](desktop-v1/) | Optional source overlay for the **1.0.3** research adapter only. Requires a separate build. See [desktop instructions](docs/DESKTOP.md). |

The SDK plugin reads the host's turn text and recent conversation context to classify instructions. It can add a fixed reading suggestion during exploration and store tool-generated text, action receipts and revisions in local SQLite. It makes no direct network requests, launches no shell commands or background jobs, reads no credentials and has no updater or telemetry. Hermes can send tool results and cues to a configured model provider and retain them in its logs. [Read the data policy](PRIVACY.md) before use.

## Reproduce the checks

Run these from the repository root in an environment with Hermes Agent v1.1.1 and its SDK on the Python path.

```sh
python -IB -X utf8 tools/check.py
python -B -X utf8 tests/test_sdk.py
hermes plugins manifest ./what-shaped-me --check
hermes plugins validate ./what-shaped-me --require-sdk --install-deps
```

The SDK tests use TestHost with synthetic turns. They exercise the registration and journal workflow without a paid model. A live chat with a provider and a public catalog install remain unverified. [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Project notice](NOTICE.md)
