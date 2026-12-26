# A Personality Plugin for Hermes Agent — What Shaped Me

[简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Guides](docs/INDEX.md) · [Language settings](docs/LANGUAGES.md) · [Screenshots](docs/SCREENSHOTS.md)

![A Personality Plugin for Hermes Agent — What Shaped Me. Every change of mind has a story. A hiker follows a sunlit trail through the hills.](docs/images/banner.png)

**What Shaped Me (来路)** · [V0.1.1](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/tag/V0.1.1) · [Checksums](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/SHA256SUMS.txt)

Hermes keeps coming back to Hokusai’s Great Wave. Does it have a favorite print, or do you keep asking it to read the same essay?

What Shaped Me gives Hermes a journal where you can check. It keeps track of who suggested reading, who picked the piece, and what made an earlier take worth a second look. When a new detail changes the picture, the first entry and the essay it cited are still there.

## Start with an ordinary conversation

Try “Rough day. Mind if I vent?” Later, ask “Do you still think the wave steals the show?” The plugin can give the model a short cue about the tone of a reply. Most small talk needs no cue at all.

## Which download do I need?

| Your Hermes Agent | Package | What you get |
| --- | --- | --- |
| 1.1.1 or later | [SDK setup](docs/INSTALL.md) · [`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip) | Six offline essays in three languages and a revisable journal. Two tools, three hooks, no panel. |
| 1.0.3 desktop | [Experimental desktop build](docs/DESKTOP.md) · [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip) | Includes the mood panel, drafts, personal notes and feedback. Requires a separate test profile. |
| Exploring the code | [`what-shaped-me-V0.1.1-source.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-source.zip) | Both builds, documentation, demo and tests. |

Windows checks used the 1.1.1 SDK and 1.0.3 desktop host. Use a **single-user test profile**. Both builds detect Chinese, English and Japanese. Send `WSM language en`, `WSM language ja`, `WSM language zh` or `WSM language auto` on its own. Desktop also has a selector in the mood panel.

## Who made the choice?

From the source archive, run `python -IB -X utf8 tools/check.py` in the folder containing this README with Python 3.11+ and SQLite. Five examples and 60 core tests run in temporary storage. No account or model is needed.

| If a reading follows… | Topic | Method |
| --- | --- | --- |
| “Read the essay on Hokusai’s wave.” | User specified | User specified |
| “Read something. You pick.” | Open | User specified |
| “Morning!” | No direction detected | No direction detected |

These examples assume a reading took place. The labels describe the choices we can observe. They cannot establish motivation or consciousness. [How the counts work](docs/BEHAVIOR.md)

## Start a journal

After [installing the SDK plugin](docs/INSTALL.md), try this in a local chat.

> Open `way_wave` with `what_shaped_me_read`. In this same turn, use `what_shaped_me_journal` to start an interest called “What catches the eye?” Cite the returned `source_ref`. Tell me whether the write is pending.

Let the turn finish. Ask for `list` and `read` in a later turn. [Walk through a counterexample](docs/EXAMPLES.md) · [Tool reference](docs/TOOLS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

## One judgment, three revisions

The first entry focuses on the wave. A second look brings the tiny mountain into focus. The third entry separates size from attention. The green `edition_matched` result confirms that the original citation still checks out.

![SDK journal output showing three revisions and a successful check of the first citation](docs/images/screens/sdk-journal.png)

The [demo script](docs/DEVELOPMENT.md) supplies the text and actions in Hermes SDK TestHost. The plugin returns the history and the source check. See [how three invitations affect the count](docs/BEHAVIOR.md) and [the mood panel exclusive to the desktop research build](docs/DESKTOP.md).

<details>
<summary>Desktop 1.0.3 only · Preview the mood panel</summary>

![Now, History and Review in the experimental desktop panel](docs/images/screens/desktop-panels.png)

[SDK journal and desktop panel](docs/SCREENSHOTS.md)

</details>

## Before you use it

Opening an essay can leave a local receipt. Sessions in one profile share an unencrypted SQLite journal. The SDK sees turn text and conversation context and may suggest a tone or a piece to read. It makes no direct network requests, runs no shell commands or background jobs and uses no credentials, telemetry or self-updater. Hermes may retain tool results and send them to its configured model provider. [Privacy and deletion](PRIVACY.md)

[Sources](docs/SOURCES.md) · [Release notes](CHANGELOG.md) · [Support](SUPPORT.md) · [Security](SECURITY.md) · [Contribute](CONTRIBUTING.md) · [Project notice](NOTICE.md) · [MIT](LICENSE)
