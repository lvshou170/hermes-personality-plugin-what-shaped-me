![来路 · What Shaped Me，翻开的书页间，一条小路通向远山](docs/images/banner-zh.png)

# What Shaped Me · 来路

[English](README.md) · [文档目录](docs/INDEX.zh-CN.md)

**Hermes人格插件-来路 · V0.1.0**

*每一次改主意，都有来路。*

你对 Hermes 说，“读点东西吧，文章你挑。”

过了几天，Hermes 写下“我好像喜欢主动找文章读”。翻开手记，它会看到一个值得琢磨的细节。那天，读书是你提议的，文章是它挑的。

「来路」把这两件事分开记录。下次再谈起这个兴趣，Hermes 可以回看当时读了什么、为什么这么想，又有哪些新经历让它改了主意。即使判断变了，最初那一页也还在。

## 我该下载哪个包

在 [V0.1.0 发布页](https://github.com/lvshou170/what-shaped-me/releases/tag/V0.1.0) 按你的 Hermes Agent 版本选择。两个安装包只需选一个。

| 你的环境 | 下载文件 | 包含的功能 |
| --- | --- | --- |
| Hermes 1.1.1 或更新版本 | [SDK 版](docs/INSTALL.zh-CN.md) · `what-shaped-me-V0.1.0-sdk.zip` | 六篇离线短文、可修订日记和引用核对。两个工具、三个钩子，无面板。 |
| Hermes 1.0.3 桌面 | [桌面实验版](docs/DESKTOP.zh-CN.md) · `what-shaped-me-V0.1.0-desktop-1.0.3.zip` | 另有心情面板、草稿、手记和行为反馈。需单独的测试配置。 |
| 想先看看代码 | `what-shaped-me-V0.1.0-source.zip` | 两个版本的源码、说明、演示和测试。 |

首次公开发布。已在 Windows 上验证 1.1.1 SDK 和 1.0.3 实验宿主，其他版本未实测。商城申请仅涉及 SDK 入口。请使用**单人测试配置**。短文、提示和措辞识别以中文为主。

## 一分钟看懂区别

解压源码包，在这份 README 所在文件夹打开终端。使用带 SQLite 的 Python 3.11 或更新版，运行 `python -IB -X utf8 tools/check.py`。程序会给出五组示例，在临时目录跑 41 项回归测试，无需账号或模型。

| 假设当轮确实发生了阅读 | 谁选题 | 谁指定了阅读做法 |
| --- | --- | --- |
| 请读《把富士山画小》 | 用户 | 用户 |
| 去读点东西，文章你挑。 | 留给助手 | 用户 |
| 早啊 | 未看到指定 | 未看到指定 |

这些标签描述能观察到的措辞和操作，无法证明模型的动机或意识。[了解判断规则](docs/BEHAVIOR.zh-CN.md)

## 写下第一条日记

[装好 SDK 版](docs/INSTALL.zh-CN.md)后，在本机私聊里试一下。

> 调用 `what_shaped_me_read` 打开 `way_wave`。同一轮里用 `what_shaped_me_journal` 建立一个兴趣话题“画面里什么最引人注意？”，引用刚才返回的 `source_ref`。告诉我这条记录是否还在等待保存。

等本轮结束，下一轮再请它用 `list` 和 `read` 核对。[完整的改判示例](docs/EXAMPLES.zh-CN.md) · [工具说明](docs/TOOLS.zh-CN.md) · [遇到问题](docs/TROUBLESHOOTING.zh-CN.md)

## 一条判断，三个版本

最初写下的是“浪占了画面的中心”。第二次回看，远处那座很小的山成了反例。第三版把大小和注意力分开了。最后一行的 `edition_matched` 表示第一版引用的短文仍能核对。

![来路 SDK 运行结果，日记从第 1 版修订到第 3 版，初次引用核验通过](docs/images/screens/sdk-journal.png)

这是[演示脚本](docs/DEVELOPMENT.zh-CN.md)在 Hermes SDK TestHost 上运行的结果。示例文字和操作由脚本给定，日记历史及核验结果由插件返回。另见[三种邀请的计数对比](docs/BEHAVIOR.zh-CN.md)和[仅桌面实验版提供的心情面板](docs/DESKTOP.zh-CN.md)。

## 使用前请留意

打开短文可能留下阅读回执。同一配置中的会话共用一本未经应用加密的 SQLite 日记。SDK 会处理当轮文字及对话上下文，也可能给出固定的阅读建议。插件本身不联网，不执行系统命令，不启动后台任务，不读取密钥，不做遥测或自行更新。Hermes 仍可能保存工具输出并传给你配置的模型服务商。[隐私和清理方法](PRIVACY.zh-CN.md)

[书架出处](docs/SOURCES.zh-CN.md) · [更新记录](CHANGELOG.zh-CN.md) · [求助](SUPPORT.zh-CN.md) · [安全反馈](SECURITY.zh-CN.md) · [参与开发](CONTRIBUTING.zh-CN.md) · [项目声明](NOTICE.zh-CN.md) · [MIT](LICENSE)
