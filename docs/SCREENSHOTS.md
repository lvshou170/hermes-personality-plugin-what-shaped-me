# What Shaped Me in action

[Home](../README.md) · [简体中文](SCREENSHOTS.zh-CN.md) · [日本語](SCREENSHOTS.ja.md)

## SDK · A second look at the wave

Follow the same entry from the first impression to the third revision. The green `edition_matched` result confirms that the text cited in the first entry still matches the original edition.

![Three journal revisions and the original citation check](images/screens/sdk-journal.png)

### Who chose the essay and who suggested reading it?

The demo tries each request in two separate sessions. Both times Hermes reads the same essay. Only the last request leaves the activity open, so only those two sessions count.

![Who chose the essay and who suggested reading it?](images/screens/sdk-choices.png)

These terminal captures come from [the demo](DEVELOPMENT.md) running in Hermes SDK 1.1.1 TestHost. It supplies scripted prompts, thoughts and actions, and labels the results returned by the plugin. [Try the four turns](EXAMPLES.md) · [How the count works](BEHAVIOR.md)

## Desktop experiment · Four views of one chat

The [1.0.3 desktop experiment](DESKTOP.md) adds this panel. The SDK build has no panel. We ran seven scripted turns in a temporary local profile and displayed the host response in the actual panel component in an isolated browser. Scrollable tabs are shown in full. Only one tab opens at a time. No personal chats or live model calls were used for these captures.

| Now | History |
| --- | --- |
| ![Now](images/screens/now-en.png) | ![History](images/screens/history-en.png) |

| Growth | Review |
| --- | --- |
| ![Growth](images/screens/growth-en.png) | ![Review](images/screens/review-en.png) |
