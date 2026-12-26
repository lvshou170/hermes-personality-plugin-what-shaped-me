# Development and verification

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](DEVELOPMENT.zh-CN.md) · [日本語](DEVELOPMENT.ja.md)

Start from the full source archive or a Git checkout. Run commands from the directory containing `tools/`. Keep real Hermes profiles, exported sessions, credentials and built archives outside your commits.

## Test layers

```sh
python -IB -X utf8 tools/check.py
python -B -X utf8 tests/test_sdk.py
hermes plugins manifest ./what-shaped-me --check
hermes plugins validate ./what-shaped-me --require-sdk --install-deps
```

1. The first command needs Python 3.11+ with SQLite. It assembles the shared modules in temporary storage and runs 60 tests, including origin classification, practice history and privacy controls. Expect `OK`. This command does not need a running Hermes instance.
2. Run the second with `hermes_sdk` from Hermes 1.1.1 importable in that Python environment. Fifteen TestHost tests simulate sessions, interruptions, writes, cue attribution and revisions.
3. The last two commands need the Hermes CLI in a disposable environment. Manifest checking loads plugin code. Validation with `--install-deps` may prepare the host runtime online. Only run them on a trusted checkout. On the release machine the SDK validator reported 16 passing checks.

## Reproduce the SDK screenshots

From the source root, use the Python environment from step 2 in a UTF-8 terminal at least 80 columns wide. Omit `--color` for plain text.

```sh
python -B -X utf8 tools/demo.py journal --lang en --color
python -B -X utf8 tools/demo.py choices --lang en --color
```

Choose `--lang en` (default), `--lang zh` or `--lang ja`. The demo gives the plugin’s choice and phase codes readable labels and displays the returned counts and source check. [Screenshots](SCREENSHOTS.md)

The first command retrieves three revisions and checks the original citation. The second simulates two sessions per prompt and reports method counts of 0, 0 and 2. The terminal screenshots show output from these commands. Each run uses temporary storage, scripted text and real tool results from the plugin in TestHost. No model is needed. The [desktop screenshot](DESKTOP.md) uses a separate host and panel.

## Desktop build

Run `python -IB -X utf8 tools/build_desktop.py` once for a fresh example profile. Follow the [desktop instructions](DESKTOP.md). The included JavaScript is generated from `tools/panel.jsx`. With a prepared Desktop checkout containing esbuild 0.28.2, verify it using `node tools/build_panel.cjs "/absolute/path/to/apps/desktop" --check`. Omit `--check` only to regenerate the file.

## What was tested

Windows development checks used Hermes Agent 1.1.1 and a separate 1.0.3 host at `0d1146454c1f98757ec420f14ab480c29dc8367e`. The latter used real tool registration with simulated admissions, 541 turns and 1,314 tool operations. That development probe is separate from the public tests above. A separate live-model exercise used fictional prompts in Chinese, English and Japanese with both builds. The SDK used TestHost, and the desktop harness simulated local session admission and completion. The model chose its own tools. We checked the stored revisions, the original source, privacy requests and language changes. On the patched builds we replayed earlier calls, then continued live. Standalone language commands now return a local receipt before inference. No full desktop application session or public catalog installation was tested. Model behavior can vary.

For changes, include a minimal synthetic case and the expected result before and after the patch. [Contributing](../CONTRIBUTING.md)
