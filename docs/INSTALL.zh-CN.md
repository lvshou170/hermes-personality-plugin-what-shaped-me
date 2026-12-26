# SDK 版安装、停用和卸载

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](INSTALL.md) · [日本語](INSTALL.ja.md)

使用 Hermes Agent **1.1.1 或更新版本**，准备一个新的本机单人测试配置。SDK 版没有额外的 Python 依赖，也不需要单独提供密钥。实际对话仍需 Hermes 自身配置好模型。1.0.3 桌面用户请看[另一份指南](DESKTOP.zh-CN.md)。

## 1. 确认环境

在测试配置对应的终端里运行 `hermes --version` 和 `hermes plugins list`。如果已有 `what-shaped-me`，先核对来源和版本，避免覆盖原安装和数据。

## 2. 安装 V0.1.1 SDK 版

关闭测试网关。解压 [`what-shaped-me-V0.1.1-sdk.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-sdk.zip)，把里面的 `what-shaped-me` 目录复制到**新建测试配置**的 `plugins/` 下。确认文件位于 `plugins/what-shaped-me/plugin.yaml`，避免多套一层目录。遇到同名文件请停止。不要把测试文件放进日常使用的配置。

```sh
hermes plugins show what-shaped-me
```

确认显示 `v0.1.1` 后继续。首次启用时 Hermes 可能联网准备隔离运行环境。[三语用法](LANGUAGES.md)

## 3. 启用并验收

```sh
hermes plugins enable what-shaped-me
hermes plugins list
```

重启测试网关，或新开绑定本机的 GUI、TUI、CLI 会话。请 Hermes 调用 `what_shaped_me_read`，不指定文章。预期是六个编号和篇名。若只有一段口头回答，请查看实际工具记录。[开始写第一条日记](EXAMPLES.zh-CN.md)

## 4. 更新、回退和卸载

记下当前提交号。先停宿主，再备份完整的[日记目录](../PRIVACY.zh-CN.md)。新版本先在另一个测试配置中验证。需要回退时，配套使用旧版程序和对应的备份。本版尚未承诺数据库向后兼容。

暂停使用时，运行 `hermes plugins disable what-shaped-me` 并重启对应宿主。若要卸载，先查看 `hermes plugins remove --help`，再在测试配置中运行 `hermes plugins remove what-shaped-me`。已存日记和宿主历史需要另外处理。[排查常见问题](TROUBLESHOOTING.zh-CN.md)
