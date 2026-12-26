# Troubleshooting and known limits

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](TROUBLESHOOTING.zh-CN.md) · [日本語](TROUBLESHOOTING.ja.md)

Start with `hermes --version` and `hermes plugins list` in the affected **test profile**. Write down the plugin version and one error code. Use invented text to reproduce the problem.

| Symptom | What to check |
| --- | --- |
| Install cannot find a plugin | A URL needs `#what-shaped-me` to select the subdirectory. Installation by a short catalog name depends on acceptance and catalog refresh. |
| No mood panel | The SDK build has no renderer. The [1.0.3 adapter](DESKTOP.md) uses the status bar. |
| `local_turn_required` or tools unavailable | Start a fresh locally bound GUI, TUI or CLI conversation. Avoid messaging, cron, forks, delegated children and shared viewers. Check the active profile. |
| `article_unavailable` | List the articles again and pass the exact ID, such as `way_wave`. |
| `invalid_fields` | Send `fields_json` as one JSON object encoded as a string. Pass `op` separately. Try `help`. |
| `missing_receipt` | Read the essay again during this turn. Use only the current `source_ref` if recording is allowed. |
| `not_recording_this_turn`, `not_recalling_this_turn` or `summary_only` | Respect the current limits. A summary request or privacy instruction can restrict later calls. |
| `one_entry_per_turn` | Finish the current turn. Read the stored state before proposing another change. |
| `stale_revision` or `stale_page` | Read again and review the latest state, or restart pagination with the original filters. |
| `source_unavailable` | Check the linked revision and available edition. Do not claim that the original text has been verified. |
| `pending_completion` but no entry later | Check for interruption, a failed turn, a changed message, a conflicting update or another profile. Recheck with `list` before retrying. |
| `journal_unavailable` | Check storage permissions and free space. Preserve the database and sidecars. Do not edit the database by hand. |

## Known limits

Windows and simulated local sessions were used for release checks. A host or model can skip a requested tool. The six essays are available in Chinese, English and Japanese. Attribution is heuristic. Results in another language can differ. The supported adapters have different storage and no automatic cross-version import. A website changing does not change an offline receipt.

[Ask for help](../SUPPORT.md) · [Report a security concern privately](../SECURITY.md)
