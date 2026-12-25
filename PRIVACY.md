# Data handling and deletion

[简体中文](PRIVACY.zh-CN.md) · [Home](README.md) · [Documentation](docs/INDEX.md)

Use a single local user per Hermes profile. Sessions in that profile share one journal. Other people with filesystem or account access may be able to read it. The plugin cannot identify different people using the same account.

## What the SDK processes

- The host supplies current input, recent conversation context and session metadata. Classification stores origin labels. A message fingerprint and staged actions can remain in memory until completion, replacement or cache eviction.
- Reading an article can leave a receipt even without an entry. Journal fields can include titles, free text, judgments, revision history, timestamps, links, hashed session or turn keys and method evidence. Free text may repeat personal information. The plugin does not automatically archive whole chats.
- During exploration the plugin may supply a fixed suggestion and record that it did so. The SDK plugin has no direct network calls, telemetry, credential access, shell commands, automatic updates or background tasks. Hermes may independently log or forward tool results and prompts to its model provider.

## Controls

“这轮不要记录” requests no recording this turn. “这轮不要回忆” limits prior journal recall. These are separate Chinese wording checks. They can miss paraphrases and do not govern host logs. For sensitive work, disable the plugin and restart the gateway before sharing information.

## Where the journal lives

The file is `journal/personal-history-v1.sqlite` under the SDK's profile-specific `ctx.services.data_dir`. SQLite has no application-level encryption here. Withdrawal and revision preserve history. Disabling or removing a plugin does not guarantee erasure.

1. Stop the host. Confirm the profile, plugin and exact database location. If uncertain, leave the files alone.
2. Move only this plugin's `journal` directory, including all database sidecars, to private storage. Never remove the host's entire profile or database.
3. Verify the result. If deletion is intended, remove the private copy after checking it. Review backups, host logs and model-provider retention separately.

The optional [desktop build](docs/DESKTOP.md) also uses settings and private state in `openchoice/`, `behavior/`, `composition/` and `evolution/`. It can access notes, drafts and local materials and display profile state. The example enables these features. Keep the entire test profile private and never upload it to Issues. [Security](SECURITY.md)
