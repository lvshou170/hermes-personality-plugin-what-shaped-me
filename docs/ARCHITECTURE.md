# How a turn becomes a journal entry

[A Personality Plugin for Hermes Agent — What Shaped Me](../README.md) · [Guides](INDEX.md) · [简体中文](ARCHITECTURE.zh-CN.md) · [日本語](ARCHITECTURE.ja.md)

The public SDK package lives in `what-shaped-me/`. The host provides session identity. Tool arguments cannot choose the data directory or declare an action independent.

```text
turn.before_start  -> pre_llm_call   -> begin
what_shaped_me_read -> receipt
what_shaped_me_journal -> pending entry
turn.reply_ready   -> post_llm_call  -> reply
turn.end           -> on_session_end -> finish
```

1. **Begin.** The adapter verifies the local binding and checks whether input is complete. It classifies lookup, recording, recall and pause restrictions. An eligible exploration can receive a fixed cue. Pending state is keyed by data directory and session, with a turn identifier. The cache holds up to 128 active visits.
2. **Read and propose.** A short-lived receipt points to a specific local edition. A journal proposal can link that receipt. Duplicate writes are refused. The catalog contains six offline texts.
3. **Match.** A non-empty reply and matching user-message fingerprint are required. The classifier can now compare the instruction with actual article IDs and titles.
4. **Settle.** The matching successful end event commits eligible activity, links, suggestions and journal data. Failed or interrupted turns lose their staged changes. A missing end event cannot confirm a write.

## Source map

| File in `what-shaped-me/` | Responsibility |
| --- | --- |
| `__init__.py` | SDK lifecycle, two tools and local session checks |
| `choice_origin.py` | Trigger, topic and method labels |
| `languages.py`, `phrasing.py` | Session language and optional tone cues for this turn. Permissions stay the same. |
| `editions.py`, `prior_editions.py` | Current English and Japanese essays and archived text for earlier citations |
| `reading_room.py` | Essay bodies, credit links and edition hashes |
| `personal_history.py` | Validation, SQLite transaction and revisions |
| `practice.py` | Matching evidence, trial state and fixed method suggestions |
| `source_integrity.py`, `source_audit.py` | Source checks and paginated review |
| `journal_help.py`, `journal_check.py` | Operation forms and field diagnostics |

The 1.0.3 build reuses core modules and supplies its own entry and host adapter from `desktop-v1/`. Its wider permissions and settlement logic are separate. The SDK package omits the renderer. [Storage](../PRIVACY.md) · [Builds](DEVELOPMENT.md)
