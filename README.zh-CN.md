# What Shaped Me · 来路

**Hermes人格插件-来路**　·　**V0.1.0 首次公开发布**

[English](README.md) · [判断规则](docs/BEHAVIOR.md) · [数据与隐私](PRIVACY.md) · [书架出处](docs/SOURCES.md) · [项目声明](NOTICE.md)

**每一次改主意，都有来路。**

你对 Hermes 说，“读点东西吧，文章你挑。”

过了几天，Hermes 写下“我好像喜欢主动找文章读”。翻开手记，它会看到一个值得琢磨的细节。那天，读书是你提议的，文章是它挑的。

「来路」把这两件事分开记录。下次再谈起这个兴趣，Hermes 可以回看当时读了什么、为什么这么想，又有哪些新经历让它改了主意。即使判断变了，最初那一页也还在。

### 先试一分钟

下载源码并解压，在包含 README 的文件夹里打开终端，运行 `python -IB -X utf8 tools/check.py`。需要带 SQLite 的 Python 3.11 或更新版。屏幕上会出现五种说法的分类，接着运行 41 项测试。测试用虚构数据，临时目录用完即清理。最后显示 `OK` 即通过。

### 安装 SDK 版

适用 Hermes Agent 1.1.1 及以上。请在新建的单人测试配置中试用。代码在 Windows 和 1.1.1 SDK 上验证。仓库公开后，下列命令安装默认分支的当前版本。要精确安装 V0.1.0，请从 GitHub Release 复制带 40 位提交号的安装命令。先查看安装提示，再启用。

```sh
hermes plugins install "https://github.com/lvshou170/what-shaped-me#what-shaped-me" --no-enable
hermes plugins enable what-shaped-me
```

重启测试网关或会话，在本机 GUI、TUI 或 CLI 私聊中试下面三轮。请观察实际工具返回。模型有时只会口头答应。

1. **第一轮**　“调用 what_shaped_me_read 打开 way_wave。用本轮的 source_ref 建一个 interest 话题，题名写‘画面里什么最重要’，记下你第一眼的判断。”如果工具返回 pending_completion，等本轮正常结束。
2. **第二轮**　“用 what_shaped_me_journal 的 list 找上次的话题，再用 read 读取它。重读 way_wave，用 revisit 写一条反例，effect 选 challenges，带上当前版本号和这次的阅读凭证。”
3. **第三轮**　“用 trace 回看第一版，再把现在和那时的判断分开说。用 source 核对第一版引用的短文。”需要修订时用 revise 新开一段，旧记录仍可回看。

六篇短文随程序提供。回执能确认工具读取过哪一版正文，无法证明助手在网页上看过原作或理解了它。SDK 版只有阅读和日记两个工具，自动做法证据限阅读。旧版的手记、草稿、行为反馈和状态栏面板在[独立桌面适配器](docs/DESKTOP.md)，不随商城入口安装。两者没有自动迁移。

### 使用边界

本版仍处于早期开发阶段。单人配置中的不同会话可以读同一本日记。用“这轮不要记录”或“这轮不要回忆”分别约束写入或回看。识别依赖措辞，涉及隐私时先停用插件。停用命令为 `hermes plugins disable what-shaped-me`，重启对应网关。已保存记录的处理见[隐私说明](PRIVACY.md)。

[MIT 许可](LICENSE) · [反馈安全问题](SECURITY.md) · [参与开发](CONTRIBUTING.md)
