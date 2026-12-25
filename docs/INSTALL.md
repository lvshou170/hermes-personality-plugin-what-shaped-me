# SDK installation and removal

[简体中文](INSTALL.zh-CN.md) · [Home](../README.md) · [Documentation](INDEX.md)

Use a fresh local, single-user profile on Hermes Agent **1.1.1 or newer**. The SDK package has no extra Python dependencies or API keys. The host still needs its own configuration to run a conversation. For a 1.0.3 desktop host use the [other guide](DESKTOP.md).

## 1. Check the target

Run `hermes --version` and `hermes plugins list` in the terminal for the test profile. If `what-shaped-me` is already present, inspect it first. Do not replace an existing installation or its data while following this walkthrough.

## 2. Install from GitHub

For the exact release, copy the command containing `--ref` and the full 40-character commit from [V0.1.0](https://github.com/lvshou170/what-shaped-me/releases/tag/V0.1.0). A tag is not a valid value for this flag in the tested CLI. The following alternative fetches the **current default branch**, which may change.

```sh
hermes plugins install "https://github.com/lvshou170/what-shaped-me#what-shaped-me" --no-enable
hermes plugins show what-shaped-me
```

The part after `#` selects the plugin directory. A Git source can trigger an unreviewed-source warning. Verify the publisher, version, source and reported capabilities before proceeding. If the repository is still private or unpublished, try the source demo in the [README](../README.md). The SDK ZIP is available for inspection. The documented installation uses Git.

## 3. Enable and confirm

```sh
hermes plugins enable what-shaped-me
hermes plugins list
```

Restart the test gateway or start a fresh bound local GUI, TUI or CLI session. Ask Hermes to call `what_shaped_me_read` with no article. Expect six IDs and titles. If the response contains prose only, inspect the tool activity. [First journal entry](EXAMPLES.md)

## 4. Update, roll back or stop

Record the exact installed revision. Stop the host before backing up the entire [journal directory](../PRIVACY.md). Test the new pinned build in a separate profile. For rollback, keep the old build and its matching backup together. No backward-compatible database migration is promised.

To stop use, run `hermes plugins disable what-shaped-me` and restart the relevant host. To remove the package, inspect `hermes plugins remove --help` and run `hermes plugins remove what-shaped-me` in that test profile. Handle the saved journal and host history separately. [Troubleshooting](TROUBLESHOOTING.md)
