# 开发、构建与验证

[人格插件-来路](../README.zh-CN.md) · [使用指南](INDEX.zh-CN.md) · [English](DEVELOPMENT.md) · [日本語](DEVELOPMENT.ja.md)

从完整源码压缩包或 Git 仓库开始。在有 `tools/` 的目录运行下列命令。真实 Hermes 配置、导出会话、密钥和构建压缩包请留在提交之外。

## 分层验证

```sh
python -IB -X utf8 tools/check.py
python -B -X utf8 tests/test_sdk.py
hermes plugins manifest ./what-shaped-me --check
hermes plugins validate ./what-shaped-me --require-sdk --install-deps
```

1. 第一条需要带 SQLite 的 Python 3.11 或更新版。它在临时目录组装共享模块，运行 60 项测试，包括来源判断、做法历史和隐私控制。最后应显示 `OK`，无需启动 Hermes。
2. 第二条需在能导入 Hermes 1.1.1 对应 `hermes_sdk` 的 Python 环境中运行。15 项 TestHost 测试模拟不同会话、中断、写入、提示归因和修订。
3. 最后两条需要在一次性测试环境使用 Hermes 命令行。清单检查会加载插件代码。带 `--install-deps` 的验证可能联网准备宿主运行环境。只对可信源码使用。本次发布环境中 SDK 校验通过 16 项检查。

## 复现 SDK 截图

在源码根目录使用上面第二项的 Python 环境。终端设为 UTF-8，建议至少 80 列。可省略 `--color` 关闭颜色。

```sh
python -B -X utf8 tools/demo.py journal --lang zh --color
python -B -X utf8 tools/demo.py choices --lang zh --color
```

用 `--lang zh`、`--lang en` 或 `--lang ja` 选择演示语言。默认英文。脚本按所选语言标注题材来源、做法和阶段，保留插件返回的计数与核验状态。 [运行截图](SCREENSHOTS.zh-CN.md)

第一条命令读取三版日记并核对首版引用。第二条在每种提示下分别模拟两次会话，输出做法的独立会话数 0、0、2。两张终端截图取自这两次运行。脚本使用临时目录，输入和想法都是示例，工具返回值由 TestHost 中的插件生成。无需在线模型。[桌面截图](DESKTOP.zh-CN.md)使用另一套宿主和面板。

## 桌面构建

运行 `python -IB -X utf8 tools/build_desktop.py` 创建一份新测试配置，随后按[桌面指南](DESKTOP.zh-CN.md)操作。发布包所附 JavaScript 来自 `tools/panel.jsx`。已准备好含 esbuild 0.28.2 的 Desktop 源码环境后，可用 `node tools/build_panel.cjs "/absolute/path/to/apps/desktop" --check` 核对。只有需要重新生成文件时才去掉 `--check`。

## 这次测到了哪里

开发验证在 Windows 上分别使用 Hermes Agent 1.1.1 和提交为 `0d1146454c1f98757ec420f14ab480c29dc8367e` 的 1.0.3 宿主。后一组使用真实工具注册和模拟会话，共 541 轮、1,314 次工具操作。该开发探针独立于上面公开的测试。另用虚构内容接入真实模型，两版都测试了中、英、日三种语言。SDK 使用 TestHost，桌面版模拟本机会话接入与完成回执。模型自行选择工具，逐轮核对日记修订、原文引用、隐私限制和语言切换。修复后回放前几轮工具调用，再接入模型续聊。独立的切换指令现由插件在模型调用前直接确认。没有测试完整桌面应用交互或公开商城安装，实际模型回答可能不同。

提交修改时请附上最小虚构示例和修复前后预期结果。[参与开发](../CONTRIBUTING.zh-CN.md)
