# Desktop research build for Hermes Agent 1.0.3

[简体中文](DESKTOP.zh-CN.md) · [Home](../README.md) · [Documentation](INDEX.md)

This optional Windows-tested adapter uses private 1.0.3 session interfaces. Its internal ID is `behavior_layer`. Its release version is **V0.1.0**. It adds a status-bar mood panel, notes, drafts and feedback. The catalog submission covers only the [SDK build](INSTALL.md).

## Mood panel preview

![Three tabs from the desktop build showing the current state, seven observations and a revised expectation](images/screens/desktop-panels.png)

The Chinese tabs show the current state, history and review from left to right. In use, one tab opens at a time. The numbers 1 and 2 on the right identify revisions of the same entry.

Seven scripted turns on a 1.0.3 test host supplied the data. We loaded that response into the release panel in an isolated browser and captured the three tabs side by side. No personal session or live model was involved. The catalog SDK build has no panel.

## Prepare a separate test profile

1. Extract `what-shaped-me-V0.1.0-desktop-1.0.3.zip` and locate `example-profile/`. It contains synthetic material and sample settings. If you have the full source archive instead, run the following from its root.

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
