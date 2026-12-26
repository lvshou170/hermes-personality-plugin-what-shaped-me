# Hermes Agent 1.0.3 桌面实验版

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](DESKTOP.md) · [日本語](DESKTOP.ja.md)

这个独立适配器使用 1.0.3 的内部会话接口，在 Windows 上验证过。内部标识仍是 `behavior_layer`，发布版本为 **V0.1.1**。它提供状态栏心情面板、手记、草稿和行为反馈。商城计划只提交 [SDK 版](INSTALL.zh-CN.md)。

## 心情面板预览

![桌面心情面板的此刻、轨迹和回望](images/screens/desktop-panels-zh.png)

从左到右是「此刻」「轨迹」「回望」。右侧的 1 和 2 是同一条记录的版本号。点右上角可以切换语言。[切换示例](LANGUAGES.md) · [查看四页原图，含「成长」](SCREENSHOTS.zh-CN.md)

我们在独立的临时配置里跑了七轮脚本操作，把宿主返回的数据交给隔离浏览器里的实际面板组件显示。可以滚动的页面已展开截全，使用时一次只打开一页。截图使用虚构示例，未接入私人聊天或在线模型。

## 单独准备测试配置

1. 解压 [`what-shaped-me-V0.1.1-desktop-1.0.3.zip`](https://github.com/lvshou170/hermes-personality-plugin-what-shaped-me/releases/download/V0.1.1/what-shaped-me-V0.1.1-desktop-1.0.3.zip)，找到 `example-profile/`，里面是虚构材料和示例设置。如果下载的是完整源码包，请在源码根目录运行下面的命令。

```sh
python -IB -X utf8 tools/build_desktop.py
```

2. 构建工具会创建 `dist/example-profile/`，目标已存在时会停止。再次构建可指定新目录，例如 `python -IB -X utf8 tools/build_desktop.py dist/demo2`。源码中的 `desktop-v1/` 只包含适配文件，单独使用会缺少共享模块。
3. 关闭测试网关，检查 `config.yaml` 和下表四个配置目录。把样例内部的文件放进独立的 1.0.3 测试配置。若目标中已有同名文件，请停止，避免覆盖。单独保管原有宿主配置和凭据。样例不提供模型配置或密钥。
4. 确认测试配置里有 `plugins/behavior_layer/plugin.yaml`，启用清单包含 `behavior_layer`，样例的 CLI 工具集包含 `evolution`。重启测试宿主，使用仅有一位参与者的本机桌面会话。检查状态栏，再让助手列出 `persona_experience` 和 `persona_journal` 可用的操作。需要有效的私聊会话绑定。

| 目录 | 用途 |
| --- | --- |
| `openchoice/` | 手记、立场与草稿的访问权限 |
| `behavior/` | 行为策略、会话状态和面板数据 |
| `composition/` | 面板状态、材料开关和一条虚构材料 |
| `evolution/` | 行为反馈、试用和有限的偏好设置 |

桌面适配器注册 `openchoice_notes`、`openchoice_studio`、`openchoice_stance`、`evolution_choose`、`evolution_propose`、`persona_experience` 和 `persona_journal`。这里不使用 SDK 工具名。面板位于状态栏，没有独立悬浮窗。

## 停用与恢复

在测试配置里停用 `behavior_layer` 并关闭对应网关。单独保管测试目录。面板未出现或权限被拒时，先核对宿主版本和本机会话。请勿为了绕过拒绝而把测试设置复制到日用配置。两个版本之间不会自动迁移日记。[隐私说明](../PRIVACY.zh-CN.md) · [构建与验证](DEVELOPMENT.zh-CN.md)
