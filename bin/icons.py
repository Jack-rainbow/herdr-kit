#!/usr/bin/env python3
"""rainbow.herdr-random-icons — random stable icon per herdr workspace.

v0.2.1: two features, one daemon, zero config.toml surface.

1. Random icon in the workspace LABEL ("🐛 my-project"). Icons live in the
   label itself — rendered by Herdr's core sidebar, persisted in session
   snapshots, claimed by no other plugin.

2. Tab tree under each space: the daemon reports $tab1/$tab2 workspace
   metadata tokens ("  ├ 1 ●", "  └ 2 ✓", "▶" marks the focused tab) for
   [ui.sidebar.spaces] rows to render. See README for the one block this
   plugin asks you to install.

Assignments map the BARE label to an icon and persist per project, so a
reopened project keeps its icon and a Herdr restart self-heals on the next
poll tick.

Modes:
  --daemon     poll every POLL_SECONDS, prefix unprefixed workspaces
  --once       single pass
  --reshuffle  re-roll every assignment, then apply
"""
import json
import pathlib
import random
import subprocess
import sys
import time

PALETTE = ["🚀", "⚡", "🐛", "📦", "🌱", "🔧",
           "📝", "🎯", "🧩", "☕", "🔮", "🤖"]
PREFIXES = tuple(icon + " " for icon in PALETTE)
SOURCE = "rainbow-icon"
STATE_DIR = pathlib.Path.home() / ".local/state/herdr/plugins/rainbow.herdr-kit"
LEGACY_STATE = pathlib.Path.home() / ".local/state/herdr/plugins/rainbow.herdr-random-icons"
STATE_FILE = STATE_DIR / "assignments.json"
POLL_SECONDS = 5
MAX_TAB_ROWS = 15  # herdr's sidebar block caps at 16 rows total; name row + 15

STATUS = {
    "working": "\u25c6",  # ◆ (● is reserved for the focus marker)
    "done": "\u2713",     # ✓
    "blocked": "\u25a0",  # ■
    "idle": "\u25cb",     # ○
    "unknown": "\u00b7",  # ·
}
FOCUS_MARK = "\u25cf"     # ● green via the $tabN rules in config.toml


def herdr(*args):
    """Run a herdr CLI call. Note: herdr rejects --flag=value; pass flags as
    separate argv items."""
    return subprocess.run(["herdr", *args], check=True,
                          capture_output=True, text=True)


def herdr_json(*args):
    return json.loads(herdr(*args).stdout)["result"]


def load_state():
    try:
        state = json.loads(STATE_FILE.read_text())
        if isinstance(state, dict):
            return state
    except (OSError, ValueError):
        pass
    try:  # migrate state from the pre-merge plugin id
        legacy = LEGACY_STATE / "assignments.json"
        state = json.loads(legacy.read_text())
        if isinstance(state, dict):
            save_state(state)
            return state
    except (OSError, ValueError):
        pass
    return {}


def save_state(state):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")


def bare(label):
    for prefix in PREFIXES:
        if label.startswith(prefix):
            return label[len(prefix):]
    return label


def pick(state, other_labels):
    used = {state[label] for label in other_labels if state.get(label) in PALETTE}
    free = [icon for icon in PALETTE if icon not in used]
    return random.choice(free or PALETTE)


def tab_lines(wtabs, focused_tab):
    lines = []
    for i, t in enumerate(wtabs[:MAX_TAB_ROWS]):
        focused = t.get("tab_id") == focused_tab
        glyph = FOCUS_MARK if focused else STATUS.get(
            t.get("agent_status"), STATUS["unknown"])
        if focused:
            lines.append("  " + glyph + " " + str(i + 1))
        else:
            branch = "\u251c " if i < len(wtabs) - 1 else "\u2514 "  # ├ └
            lines.append("  " + branch + str(i + 1) + " " + glyph)
    # no fold marker: overflow tabs live in the scrollable tree pane
    # (rainbow.herdr-tab-tree) instead of a "+N" suffix
    return lines


def report_tabs(wid, lines, current):
    """Report only the tokens whose desired value differs from what the
    snapshot already shows — event hooks call this on every focus flip, so
    the no-op path must stay cheap."""
    for slot in range(MAX_TAB_ROWS):
        name = "tab%d" % (slot + 1)
        desired = lines[slot] if slot < len(lines) else None
        if current.get(name) == desired:
            continue
        if desired is not None:
            herdr("workspace", "report-metadata", wid,
                  "--source", SOURCE, "--token", name + "=" + desired)
        else:
            herdr("workspace", "report-metadata", wid,
                  "--source", SOURCE, "--clear-token", name)


def ensure(state, reshuffle=False):
    snap = herdr_json("api", "snapshot")["snapshot"]
    spaces = snap.get("workspaces") or []
    tabs = snap.get("tabs") or []
    focused_tab = snap.get("focused_tab_id")

    by_ws = {}
    for t in tabs:  # snapshot order == tab-bar display order; keep it
        by_ws.setdefault(t.get("workspace_id"), []).append(t)

    labels = list(dict.fromkeys(
        bare(w["label"]) for w in spaces if bare(w["label"])))
    if reshuffle:
        for label in labels:
            state[label] = pick(state, [l for l in labels if l != label])
        save_state(state)

    changed = False
    for w in spaces:
        label = bare(w["label"])
        wid = w["workspace_id"]

        # 1. icon prefix on the label
        if label:
            icon = state.get(label)
            if icon not in PALETTE:
                icon = pick(state, [l for l in labels if l != label])
                state[label] = icon
                changed = True
            wanted = icon + " " + label
            if w["label"] != wanted:
                herdr("workspace", "rename", wid, wanted)

        # 2. tab tree tokens — position numbers match the tab bar;
        #    only tokens whose value changed get reported
        wtabs = by_ws.get(wid, [])
        report_tabs(wid, tab_lines(wtabs, focused_tab),
                    w.get("tokens") or {})

    if changed:
        save_state(state)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if mode == "--reshuffle":
        ensure(load_state(), reshuffle=True)
    elif mode == "--once":
        ensure(load_state())
    elif mode == "--daemon":
        while True:
            try:
                ensure(load_state())
            except Exception:
                pass  # herdr socket may be down mid-restart; keep polling
            time.sleep(POLL_SECONDS)
    else:
        sys.exit("usage: icons.py [--daemon | --once | --reshuffle]")


if __name__ == "__main__":
    main()
