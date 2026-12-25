# 桌面实验版 · Optional v1.0.3 research adapter

This separate build targets the private session interfaces of Hermes Agent **v1.0.3**. It includes seven tools, the mood panel, notes, drafts and behaviour feedback. Only the SDK directory is proposed for catalog review. Never install this adapter over an existing `behavior_layer`.

## 构建一个空白样例

在仓库根目录运行 `python -IB -X utf8 tools/build_desktop.py`。脚本只创建新的 `dist/example-profile/`，包含插件和启用功能的样例配置。目标已存在时会停止。再次构建可带一个新的空目录名，例如 `python -IB -X utf8 tools/build_desktop.py dist/demo2`。已下载 desktop 实验包可直接解压查看。

- `plugins/behavior_layer/` 是组装后的插件。源码目录 `desktop-v1/` 只有差异文件，需与共享模块一起构建。
- `config.yaml` 仅为最小测试配置。另有四个设置目录，启用材料、状态面板、手记、草稿、立场、行为和成长记录。提供一段虚构样例，不附带模型密钥或运行数据。
- 仅供已经装有 [Hermes v1.0.3](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.3) 的隔离测试环境使用。在专门新建的测试配置中放入这些目录，并检查启用项。若已有同名文件请停止，避免覆盖。勿把范围更广的实验版与 SDK 版装进同一个配置。
- 在测试配置重启后，使用仅一位参与者的本机桌面私聊。检查状态栏和 `persona_experience`、`persona_journal` 工具。状态栏面板保留，独立悬浮窗已移除。出现权限拒绝时先检查宿主版本、会话归属和测试设置。
- 结束测试后停用 `behavior_layer`、停止测试网关，单独保管测试目录。不要向公开问题区上传这个目录。

## Panel source

The checked-in `desktop-v1/desktop/plugin.js` is built from `tools/panel.jsx`. With a prepared Desktop checkout containing esbuild 0.28.2, run `node tools/build_panel.cjs "/absolute/path/to/apps/desktop" --check`. Omitting `--check` regenerates the JS. No Node dependency is needed for the SDK package or to assemble the included overlay.

## Verification scope

Windows, Hermes v1.0.3 at `0d1146454c1f98757ec420f14ab480c29dc8367e`. The development probe used a disposable profile, simulated turn admission and real host tool registration. It exercised 541 simulated turns and 1,314 tool operations. No live gateway, provider or visual desktop session was tested.
