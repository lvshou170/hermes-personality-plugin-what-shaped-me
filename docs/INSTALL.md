# SDK installation and removal

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](INSTALL.zh-CN.md) · [日本語](INSTALL.ja.md)

Use a fresh local, single-user profile on Hermes Agent **1.1.1 or newer**. The SDK package has no extra Python dependencies or API keys. The host still needs its own configuration to run a conversation. For a 1.0.3 desktop host use the [other guide](DESKTOP.md).

## 1. Check the target

Run `hermes --version` and `hermes plugins list` in the terminal for the test profile. If `what-shaped-me` is already present, inspect it first. Do not replace an existing installation or its data while following this walkthrough.

## 2. Install the V0.1.1 SDK package

Stop the test gateway. Extract [`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip) and copy its `what-shaped-me` folder into the `plugins/` directory of a **fresh test profile**. Check for `plugins/what-shaped-me/plugin.yaml`. Stop if the destination already exists. Keep this separate from your regular configuration.

```sh
hermes plugins show what-shaped-me
```

Confirm that the version is `v0.1.1`. Hermes may download its isolated runtime when first enabled. [Language settings](LANGUAGES.md)

## 3. Enable and confirm

```sh
hermes plugins enable what-shaped-me
hermes plugins list
```

Restart the test gateway or start a fresh bound local GUI, TUI or CLI session. Ask Hermes to call `what_shaped_me_read` with no article. Expect six IDs and titles. If the response contains prose only, inspect the tool activity. [First journal entry](EXAMPLES.md)

## 4. Update, roll back or stop

Record the exact installed revision. Stop the host before backing up the entire [journal directory](../PRIVACY.md). Test the new pinned build in a separate profile. For rollback, keep the old build and its matching backup together. No backward-compatible database migration is promised.

To stop use, run `hermes plugins disable what-shaped-me` and restart the relevant host. To remove the package, inspect `hermes plugins remove --help` and run `hermes plugins remove what-shaped-me` in that test profile. Handle the saved journal and host history separately. [Troubleshooting](TROUBLESHOOTING.md)
