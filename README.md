# rainbow.herdr-kit

[English](README.md) · [简体中文](README.zh-CN.md)

Two sidebar upgrades for [Herdr](https://herdr.dev), one plugin.

| | |
| --- | --- |
| ![icons + tab tree](assets/sidebar.png) | ![tree pane](assets/tree-pane.png) |

## 1 · Icons + tab tree in the native sidebar

- **Random stable icon per workspace** — drawn from a 12-glyph emoji
  palette with distinct natural colors. The icon lives in the workspace
  label itself: rendered by Herdr's own sidebar, persisted in session
  snapshots, claimed by no other plugin.
- **Tab tree under every space** — `├ 1 ◆` / `└ 2 ✓` rows rendered from
  live metadata, position numbers matching the tab bar.
- **Green focus mark** — the focused tab renders as a **green solid
  circle** (`●`, bold), moving within ~0.2 s of every focus change.
- **Zero config surface for the daemon** — nothing to clobber, everything
  self-heals after a restart.

## 2 · Clickable tree pane (the sidebar, upgraded)

- **Every tab, no folding** — the view scrolls (`↑↓` / `jk`, `PgUp` /
  `PgDn`, mouse wheel) when the tree outgrows the pane.
- **Click a tab row to focus that tab** — or move with `↑↓` / `jk` and
  press `Enter`. `▶` marks the currently focused tab.
- **Auto-opens at boot**, pinned to the leftmost slot via `pane.swap`;
  `q` / `esc` closes, the `open` action (bind it to `prefix+t`) re-opens.

## Legend

| glyph | meaning |
| --- | --- |
| `●` (green, bold) | focused tab |
| `◆` | agent working |
| `✓` | agent done |
| `■` | agent blocked |
| `○` / `·` | idle / unknown |

## Requirements

- Herdr ≥ 0.9.0
- `python3` (stdlib only — no packages)

## Install

```sh
herdr plugin link ~/herdr-plugins/herdr-kit --enabled
```

Or from GitHub once published:

```sh
herdr plugin install <you>/herdr-kit
```

The icons daemon and the tree pane both start with Herdr. Focus and status
updates are event-driven (`tab.focused`, `pane.agent_status_changed`) —
~0.2 s, with a 5 s poll as a safety net.

## Config

Two optional snippets for Herdr's `config.toml`.

The sidebar rows (icon + label + 15 tab rows; Herdr caps a sidebar block at
16 rows and skips empty ones — do not put this inside another plugin's
managed block):

```toml
# >>> herdr-kit sidebar block
[ui.sidebar.spaces]
row_gap = 0
rows = [[{ token = "state_icon" }, { token = "workspace" }], [{ token = "$tab1" }], [{ token = "$tab2" }], [{ token = "$tab3" }], [{ token = "$tab4" }], [{ token = "$tab5" }], [{ token = "$tab6" }], [{ token = "$tab7" }], [{ token = "$tab8" }], [{ token = "$tab9" }], [{ token = "$tab10" }], [{ token = "$tab11" }], [{ token = "$tab12" }], [{ token = "$tab13" }], [{ token = "$tab14" }], [{ token = "$tab15" }]]
# <<< herdr-kit sidebar block
```

Keybindings:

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

## Use

| How | What |
| --- | --- |
| automatic | icons for new workspaces; restarts self-heal; focus/status follow events |
| `prefix+i` / `reshuffle` action | re-roll every icon |
| pin an icon | edit `~/.local/state/herdr/plugins/rainbow.herdr-kit/assignments.json` (`{ "my-project": "🚀" }`), picked up next tick |
| `prefix+t` / `tree-open` action | open the tree pane; click rows to focus tabs, `q` closes |

## Notes

- Same-named workspaces share one icon (same project, same mark).
- Renaming plugins (e.g. herdr-plugin-renamer) are fine: the daemon
  re-applies its prefix every tick.
- Works alongside herdr-radar and herdr-icon-agent-ui — different objects
  (workspaces vs agents/panes), no managed-block overlap.
- Migrating from the pre-merge `rainbow.herdr-random-icons`? Icon
  assignments carry over automatically on first run.

## Uninstall

```sh
herdr plugin unlink rainbow.herdr-kit
```

## License

MIT
