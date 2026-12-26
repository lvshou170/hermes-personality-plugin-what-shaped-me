# 人格插件-来路

[English](README.md) · [日本語](README.ja.md) · [使用指南](docs/INDEX.zh-CN.md) · [切换语言](docs/LANGUAGES.md) · [运行截图](docs/SCREENSHOTS.zh-CN.md)

![人格插件-来路。山间的金色小路通向远方。每一次改主意，都有来路。](docs/images/banner-zh.png)

**给 Hermes Agent 用的人格插件**　·　What Shaped Me　·　[V0.1.1](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/tag/V0.1.1) · [校验值](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/SHA256SUMS.txt)

“你怎么又挑了这篇？是不是特别喜欢北斋？”

光看书架上多了几次阅读记录，很难说。也许每次都是你点的题。也可能你只说了句“随便读点什么吧”，Hermes 自己又选了那道浪。

来路会把**谁提议读、谁挑了文章、后来为什么改了看法**分开记。下次聊起这个兴趣，可以翻回当时的日记和原文，看看最早的判断还站不站得住。

## 从一句家常话开始

可以说“今天有点烦，先听我吐槽两句”，也可以问“上回你说浪最抢眼，现在还这么看吗？”来路有时会给模型一句语气提示。日常聊天不用先建日记，模型也未必每轮都会收到提示。

## 我该下载哪个包

先看你的 Hermes Agent 版本，两个插件包选一个就够了。

| 你的环境 | 下载文件 | 包含的功能 |
| --- | --- | --- |
| Hermes 1.1.1 或更新版本 | [SDK 版](docs/INSTALL.zh-CN.md) · [`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip) | 六篇离线短文、可修订日记和引用核对。两个工具、三个钩子，无面板。 |
| Hermes 1.0.3 桌面 | [桌面实验版](docs/DESKTOP.zh-CN.md) · [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip) | 另有心情面板、草稿、手记和行为反馈。需单独的测试配置。 |
| 想先看看代码 | [`what-shaped-me-V0.1.1-source.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-source.zip) | 两个版本的源码、说明、演示和测试。 |

Windows 测试使用 1.1.1 SDK 和 1.0.3 实验宿主，请用**独立单人测试配置**。两版会自动识别中、英、日语，也能在对话中单独发送 `来路语言 日语`、`来路语言 英语`、`来路语言 中文` 或 `来路语言 自动`。桌面版还可以在心情面板中切换。

## 是谁选了这篇文章？

解压源码包，在这份 README 所在文件夹打开终端。使用带 SQLite 的 Python 3.11 或更新版，运行 `python -IB -X utf8 tools/check.py`。程序会给出五组示例，在临时目录运行 60 项核心测试，无需账号或模型。

| 假设当轮确实发生了阅读 | 谁选题 | 谁指定了阅读做法 |
| --- | --- | --- |
| 请读《把富士山画小》 | 用户 | 用户 |
| 去读点东西，文章你挑。 | 留给助手 | 用户 |
| 早啊 | 未看到指定 | 未看到指定 |

这些标签描述能观察到的措辞和操作，无法证明模型的动机或意识。[了解判断规则](docs/BEHAVIOR.zh-CN.md)

## 让 Hermes 写下第一条日记

[装好 SDK 版](docs/INSTALL.zh-CN.md)后，在本机私聊里试一下。

> 调用 `what_shaped_me_read` 打开 `way_wave`。同一轮里用 `what_shaped_me_journal` 建立一个兴趣话题“画面里什么最引人注意？”，引用刚才返回的 `source_ref`。告诉我这条记录是否还在等待保存。

等本轮结束，下一轮再请它用 `list` 和 `read` 核对。[完整的改判示例](docs/EXAMPLES.zh-CN.md) · [工具说明](docs/TOOLS.zh-CN.md) · [遇到问题](docs/TROUBLESHOOTING.zh-CN.md)

## 同一条日记，改了两次看法

“最先抓住我目光的是浪。”这是日记里的第一句话。再看一眼，远处那座小小的富士山却能稳住整幅画。到了第三版，画得最大和最引人注意成了两回事。绿色的 `edition_matched` 表示第一版引用的短文仍能核对。

![来路 SDK 运行结果，日记从第 1 版修订到第 3 版，初次引用核验通过](docs/images/screens/sdk-journal-zh.png)

这是[演示脚本](docs/DEVELOPMENT.zh-CN.md)在 Hermes SDK TestHost 上运行的结果。示例文字和操作由脚本给定，日记历史及核验结果由插件返回。另见[三种邀请的计数对比](docs/BEHAVIOR.zh-CN.md)和[仅桌面实验版提供的心情面板](docs/DESKTOP.zh-CN.md)。

<details>
<summary>仅限 1.0.3 桌面实验版 · 展开心情面板预览</summary>

![桌面心情面板的此刻、轨迹和回望](docs/images/screens/desktop-panels-zh.png)

[SDK 日记与桌面心情面板](docs/SCREENSHOTS.zh-CN.md)

</details>

## 使用前请留意

打开短文可能留下阅读回执。同一配置中的会话共用一本未经应用加密的 SQLite 日记。SDK 会处理当轮文字及对话上下文，也可能给出简短的语气提示或阅读建议。插件本身不联网，不执行系统命令，不启动后台任务，不读取密钥，不做遥测或自行更新。Hermes 仍可能保存工具输出并传给你配置的模型服务商。[隐私和清理方法](PRIVACY.zh-CN.md)

[书架出处](docs/SOURCES.zh-CN.md) · [更新记录](CHANGELOG.zh-CN.md) · [求助](SUPPORT.zh-CN.md) · [安全反馈](SECURITY.zh-CN.md) · [参与开发](CONTRIBUTING.zh-CN.md) · [项目声明](NOTICE.zh-CN.md) · [MIT](LICENSE)
