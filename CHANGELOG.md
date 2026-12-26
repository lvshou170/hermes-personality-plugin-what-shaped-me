# Changelog

[A Personality Plugin for Hermes Agent — What Shaped Me](README.md) · [Guides](docs/INDEX.md) · [简体中文](CHANGELOG.zh-CN.md) · [日本語](CHANGELOG.ja.md)

## [V0.1.1](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/tag/V0.1.1) · 2026-12-26

- Automatic detection and manual selection of Chinese, English and Japanese in both builds. Desktop adds a panel selector and English and Japanese feedback phrases.
- Standalone language commands return a local confirmation. Improved attribution when a user asks to reopen a particular Japanese or English essay.
- The shelf offers six essays in three languages. The English and Japanese pieces have their own titles, observations and questions. Older citations still open the text that was read.
- Both builds can suggest a tone that fits the current exchange. The desktop panel gives longer labels room to fit on a single line.
- Casual suggestions and preferences no longer imply a request to revisit a past opinion. Desktop chat cues leave room for short replies and jokes.
- Added English and Japanese recording and recall restrictions, attribution rules and multilingual regression tests. [Usage](docs/LANGUAGES.md)
- Added Japanese guides and links between equivalent pages in all three languages.

## V0.1.0 · First public release

- **Reading.** List six Chinese essays offline and attach a same-turn receipt to a journal entry. Check the cited edition later.
- **Revision.** Add a counterexample, revisit earlier evidence, amend an answer or start a new cycle while preserving previous judgments.
- **Attribution.** Separate who suggested a topic from who requested a method. Count actual matching actions across eligible sessions.
- **Two packages.** SDK tools for Hermes Agent ≥1.1.1 and a separate desktop experiment for 1.0.3 with notes, drafts, feedback and a mood panel.

**Before installing** — Start with a fresh single-user profile. The two builds have separate storage and no automatic migration. Chinese wording rules have known limits. [Choose a package](README.md) · [Known issues](docs/TROUBLESHOOTING.md)
