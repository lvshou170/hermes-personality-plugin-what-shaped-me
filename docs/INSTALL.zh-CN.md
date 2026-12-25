# SDK 版安装、停用和卸载

[English](INSTALL.md) · [项目首页](../README.zh-CN.md) · [文档目录](INDEX.zh-CN.md)

使用 Hermes Agent **1.1.1 或更新版本**，准备一个新的本机单人测试配置。SDK 版没有额外的 Python 依赖，也不需要单独提供密钥。实际对话仍需 Hermes 自身配置好模型。1.0.3 桌面用户请看[另一份指南](DESKTOP.zh-CN.md)。

## 1. 确认环境

在测试配置对应的终端里运行 `hermes --version` 和 `hermes plugins list`。如果已有 `what-shaped-me`，先核对来源和版本，避免覆盖原安装和数据。

## 2. 从 GitHub 安装

需要精确安装首发版时，请从 [V0.1.0 发布页](https://github.com/lvshou170/what-shaped-me/releases/tag/V0.1.0)复制带 `--ref` 和 40 位提交号的命令。实测 CLI 的这个参数不能填版本标签。下列命令会获取**当时默认分支的内容**，日后可能变化。

```sh
hermes plugins install "https://github.com/lvshou170/what-shaped-me#what-shaped-me" --no-enable
hermes plugins show what-shaped-me
```

网址中 `#` 后面指向插件子目录。直接从 Git 安装可能出现来源未经商城审核的提醒。先核对作者、版本、源码和能力列表，再决定启用。仓库尚未公开时，可以先按[首页](../README.zh-CN.md)运行源码演示。SDK 压缩包供解压检查，这里的安装方式使用 Git。

## 3. 启用并验收

```sh
hermes plugins enable what-shaped-me
hermes plugins list
```

重启测试网关，或新开绑定本机的 GUI、TUI、CLI 会话。请 Hermes 调用 `what_shaped_me_read`，不指定文章。预期是六个编号和篇名。若只有一段口头回答，请查看实际工具记录。[开始写第一条日记](EXAMPLES.zh-CN.md)

## 4. 更新、回退和卸载

记下当前提交号。先停宿主，再备份完整的[日记目录](../PRIVACY.zh-CN.md)。新版本先在另一个测试配置中验证。需要回退时，配套使用旧版程序和对应的备份。本版尚未承诺数据库向后兼容。

暂停使用时，运行 `hermes plugins disable what-shaped-me` 并重启对应宿主。若要卸载，先查看 `hermes plugins remove --help`，再在测试配置中运行 `hermes plugins remove what-shaped-me`。已存日记和宿主历史需要另外处理。[排查常见问题](TROUBLESHOOTING.zh-CN.md)
