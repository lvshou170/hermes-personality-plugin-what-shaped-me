# Desktop research build for Hermes Agent 1.0.3

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](DESKTOP.zh-CN.md) · [日本語](DESKTOP.ja.md)

This optional Windows-tested adapter uses private 1.0.3 session interfaces. Its internal ID is `behavior_layer`. Its release version is **V0.1.1**. It adds a status-bar mood panel, notes, drafts and feedback. The planned catalog entry covers only the [SDK build](INSTALL.md).

## Mood panel preview

![Now, History and Review in the experimental desktop panel](images/screens/desktop-panels.png)

From left to right, the panel shows Now, History and Review. The numbers 1 and 2 mark revisions of one entry. Use the selector in the upper right to change languages. [Language settings](LANGUAGES.md) · [All four tabs, including Growth](SCREENSHOTS.md)

The SDK build has no panel. We ran seven scripted turns in a temporary local profile and displayed the host response in the actual panel component in an isolated browser. Scrollable tabs are shown in full. Only one tab opens at a time. No personal chats or live model calls were used for these captures.

## Prepare a separate test profile

1. Extract [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip) and locate `example-profile/`. It contains synthetic material and sample settings. If you have the full source archive instead, run the following from its root.

```sh
python -IB -X utf8 tools/build_desktop.py
```

2. The builder creates `dist/example-profile/` and refuses to overwrite an existing folder. Pass a fresh output path, for example `python -IB -X utf8 tools/build_desktop.py dist/demo2`, for another build. The source directory `desktop-v1/` alone lacks shared modules.
3. With the test gateway stopped, inspect `config.yaml` and the four settings directories below. Put the contents of the example into an isolated 1.0.3 profile. Stop if a destination file already exists. Preserve your own host configuration and credentials separately. The sample has no model configuration or keys.
4. Confirm `plugins/behavior_layer/plugin.yaml` is in the test profile, the enabled list includes `behavior_layer` and the sample CLI toolsets include `evolution`. Restart that test host. Use a local desktop conversation with one participant. Check for the panel and ask for the available entries in `persona_experience` and `persona_journal`. A private session binding is required.

| Directory | Purpose |
| --- | --- |
| `openchoice/` | Notes, stance and draft access |
| `behavior/` | Behaviour policy, state and panel data |
| `composition/` | Panel status, materials and one synthetic item |
| `evolution/` | Feedback, trials and bounded preferences |

The adapter registers `openchoice_notes`, `openchoice_studio`, `openchoice_stance`, `evolution_choose`, `evolution_propose`, `persona_experience` and `persona_journal`. SDK tool names do not apply here. The panel is in the status bar. There is no separate floating window.

## Stop and recover

Disable `behavior_layer` in the test profile and stop its gateway. Keep that profile private. If the panel or permissions fail, verify the host version and local session before changing anything. Do not copy settings into your daily profile to work around a refusal. There is no automatic transfer to the SDK journal. [Privacy](../PRIVACY.md) · [Build and validation](DEVELOPMENT.md)
