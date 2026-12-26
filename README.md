![What Shaped Me · 来路 — A trail leads from an open book into the hills](docs/images/banner.png)

# What Shaped Me · 来路

[简体中文](README.zh-CN.md) · [Documentation](docs/INDEX.md)

**A personality plugin for Hermes Agent · V0.1.0**

*Every change of mind has a story.*

“Read something,” you tell Hermes. “You pick the article.”

Days later Hermes writes, “I seem to enjoy looking for articles on my own.” The journal shows a detail worth remembering. You suggested reading. Hermes picked the article.

What Shaped Me records those choices separately. You can follow a judgment back to the version of an essay that prompted it, add a counterexample, and see how the judgment changed without losing the first entry.

## Pick one build

| Your Hermes Agent | Download from the [V0.1.0 release](https://github.com/lvshou170/what-shaped-me/releases/tag/V0.1.0) | What you get |
| --- | --- | --- |
| 1.1.1 or later | [SDK setup](docs/INSTALL.md) · `what-shaped-me-V0.1.0-sdk.zip` | Six offline Chinese essays and a revisable journal. Two tools, three hooks, no panel. |
| 1.0.3 desktop | [Research adapter](docs/DESKTOP.md) · `what-shaped-me-V0.1.0-desktop-1.0.3.zip` | Includes the mood panel, drafts, personal notes and feedback. Requires a separate test profile. |
| Exploring the code | `what-shaped-me-V0.1.0-source.zip` | Both builds, documentation, demo and tests. |

First public release. Windows was tested with the 1.1.1 SDK and the 1.0.3 research host. Other hosts are unverified. Only the SDK directory is intended for catalog review. Use a **single-user test profile**. The essays, most prompts and intent detection are Chinese-first. English documentation includes Chinese prompts for reproduction.

## See the difference

From the source archive, run `python -IB -X utf8 tools/check.py` in the folder containing this README with Python 3.11+ and SQLite. Five examples and 41 regression tests run in temporary storage. No account or model is needed.

| If a reading follows… | Topic | Method |
| --- | --- | --- |
| “请读《把富士山画小》” · Read this title | User specified | User specified |
| “去读点东西，文章你挑。” · You pick the article | Open | User specified |
| “早啊” · Good morning | No direction detected | No direction detected |

These are observations about available wording and tool actions. They cannot establish motivation or consciousness. [How the counts work](docs/BEHAVIOR.md)

## Start a journal

After [installing the SDK plugin](docs/INSTALL.md), try this in a local chat.

> Open `way_wave` with `what_shaped_me_read`. In this same turn, use `what_shaped_me_journal` to start an interest called “What catches the eye?” Cite the returned `source_ref`. Tell me whether the write is pending.

Let the turn finish. Ask for `list` and `read` in a later turn. [Walk through a counterexample](docs/EXAMPLES.md) · [Tool reference](docs/TOOLS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

## One judgment, three revisions

The first entry focuses on the wave. A second look brings the tiny mountain into focus. The third entry separates size from attention. The last line, `edition_matched`, confirms that the original citation still checks out.

![SDK journal output showing three revisions and a successful check of the first citation](docs/images/screens/sdk-journal.png)

The [demo script](docs/DEVELOPMENT.md) supplies the text and actions in Hermes SDK TestHost. The plugin returns the history and the source check. See [how three invitations affect the count](docs/BEHAVIOR.md) and [the mood panel exclusive to the desktop research build](docs/DESKTOP.md).

## Before you use it

Opening an essay can leave a local receipt. Sessions in one profile share an unencrypted SQLite journal. The SDK sees turn text and conversation context and may offer a fixed reading suggestion. It makes no direct network requests, runs no shell commands or background jobs and uses no credentials, telemetry or self-updater. Hermes may retain tool results and send them to its configured model provider. [Privacy and deletion](PRIVACY.md)

[Sources](docs/SOURCES.md) · [Release notes](CHANGELOG.md) · [Support](SUPPORT.md) · [Security](SECURITY.md) · [Contribute](CONTRIBUTING.md) · [Project notice](NOTICE.md) · [MIT](LICENSE)
