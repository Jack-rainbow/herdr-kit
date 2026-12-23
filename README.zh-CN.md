# rainbow.herdr-kit

[English](README.md) · [简体中文](README.zh-CN.md)

为 [Herdr](https://herdr.dev) 提供的两个侧边栏升级，合在一个插件里。

| | |
| --- | --- |
| ![icons + tab tree](assets/sidebar.png) | ![tree pane](assets/tree-pane.png) |

## 1 · 原生侧栏：图标 + tab 树

- **每工作区一个随机稳定图标** —— 从 12 个色彩各异的 emoji 色板抽取。
  图标直接写进工作区 label：由 Herdr 原生侧栏渲染、随会话快照持久化、
  不被任何其它插件占用。
- **每个 space 下方显示 tab 树** —— `├ 1 ◆` / `└ 2 ✓` 行由实时元数据渲
  染，编号与 tab 栏一致。
- **绿色聚焦标记** —— 聚焦的 tab 渲染为**绿色实心圆圈**（`●`，加粗），
  焦点切换后 ~0.2 秒内跟随。
- **daemon 零配置面** —— 无处可被破坏，重启后一切自愈。

## 2 · 可点击的树形面板（升级版侧栏）

- **全部 tab，不做折叠** —— 树超出面板高度时自动滚动（`↑↓` / `jk`、
  `PgUp` / `PgDn`、鼠标滚轮）。
- **点击 tab 行即跳转** —— 或 `↑↓` / `jk` + `回车`；`▶` 标记当前聚焦。
- **开机自动打开** —— 通过 `pane.swap` 固定在落地视图最左侧；`q` /
  `esc` 关闭，`open` 动作（绑到 `prefix+t`）呼回。
- **零 config.toml 依赖** —— 插件窗格实现，非托管区块，与 herdr-radar、
  herdr-icon-agent-ui、其它插件互不冲突。

## 符号说明

| 字形 | 含义 |
| --- | --- |
| `●`（绿色加粗） | 当前聚焦的 tab |
| `◆` | agent 工作中 |
| `✓` | agent 已完成 |
| `■` | agent 被阻塞 |
| `○` / `·` | 空闲 / 未知 |

## 环境要求

- Herdr ≥ 0.9.0
- `python3`（纯标准库）

## 安装

```sh
herdr plugin link ~/herdr-plugins/herdr-kit --enabled
```

或发布后从 GitHub 安装：

```sh
herdr plugin install <you>/herdr-kit
```

图标 daemon 与树面板都随 Herdr 启动。焦点和状态更新由事件驱动
（`tab.focused`、`pane.agent_status_changed`）——约 0.2 秒，另有 5 秒轮
询兜底。

## 配置

`config.toml` 里有两段可选配置。

侧栏行（图标 + label + 15 个 tab 行；Herdr 侧栏区块上限 16 行并自动跳
过空行——**不要**放进其它插件的托管区块内）：

```toml
# >>> herdr-kit sidebar block
[ui.sidebar.spaces]
row_gap = 0
rows = [[{ token = "state_icon" }, { token = "workspace" }], [{ token = "$tab1" }], [{ token = "$tab2" }], [{ token = "$tab3" }], [{ token = "$tab4" }], [{ token = "$tab5" }], [{ token = "$tab6" }], [{ token = "$tab7" }], [{ token = "$tab8" }], [{ token = "$tab9" }], [{ token = "$tab10" }], [{ token = "$tab11" }], [{ token = "$tab12" }], [{ token = "$tab13" }], [{ token = "$tab14" }], [{ token = "$tab15" }]]
# <<< herdr-kit sidebar block
```

快捷键：

```toml
[[keys.command]]
key = "prefix+i"
type = "plugin_action"
command = "rainbow.herdr-kit.reshuffle"
description = "reshuffle space icons"

[[keys.command]]
key = "prefix+t"
type = "plugin_action"
command = "rainbow.herdr-kit.tree-open"
description = "tab tree sidebar"
```

## 使用

| 方式 | 功能 |
| --- | --- |
| 自动 | 新工作区自动图标；重启自愈；聚焦/状态事件驱动跟随 |
| `prefix+i` / `reshuffle` 动作 | 重摇全部图标 |
| 固定图标 | 编辑 `~/.local/state/herdr/plugins/rainbow.herdr-kit/assignments.json`（`{ "my-project": "🚀" }`），下一轮询生效 |
| `prefix+t` / `tree-open` 动作 | 打开树面板；点击行聚焦 tab，`q` 关闭 |

## 说明

- 同名工作区共享同一图标（同项目同标记）。
- 与重命名类插件（如 herdr-plugin-renamer）共存：daemon 每轮询重新加前
  缀，图标不受影响。
- 与 herdr-radar、herdr-icon-agent-ui 共存——对象不同（工作区 vs
  agent/pane），无托管区块重叠。
- 从合并前的 `rainbow.herdr-random-icons` 迁移？图标分配会在首次运行时
  自动继承。

## 卸载

```sh
herdr plugin unlink rainbow.herdr-kit
```

## License

MIT
