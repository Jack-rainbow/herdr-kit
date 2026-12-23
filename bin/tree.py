#!/usr/bin/env python3
"""Tab tree sidebar pane (rainbow.herdr-tab-tree).

Renders Herdr workspaces with their tabs nested beneath as a tree, with live
agent status and a focus marker. Every tab is shown — no folding; the view
scrolls when the tree outgrows the pane.

Keys: ↑↓ / jk move (auto-scrolls), PgUp/PgDn page, Enter focuses the
selected tab, ▶ marks the currently focused tab, q / esc exits.

Data source: `herdr api snapshot` (polled ~3x/s).
Tab switching: `herdr tab focus <tab_id>`.
"""
import curses
import json
import subprocess
import sys

POLL_MS = 300  # input timeout == poll cadence

# agent_status -> (glyph, curses color index 1..4)
STATUS = {
    "working": ("\u25cf", 3),  # ● yellow
    "done": ("\u2713", 2),     # ✓ green
    "blocked": ("\u25a0", 1),  # ■ red
    "idle": ("\u25cb", 4),     # ○ dim
    "unknown": ("\u00b7", 4),  # · dim
}


def snapshot():
    out = subprocess.run(["herdr", "api", "snapshot"], capture_output=True,
                         text=True, check=True).stdout
    return json.loads(out)["result"]["snapshot"]


def focus_tab(tab_id):
    subprocess.run(["herdr", "tab", "focus", tab_id], check=False,
                   capture_output=True, text=True)


def rows_from(snap):
    """Flatten (workspace, tab) pairs into display rows, in tab-bar order."""
    workspaces = snap.get("workspaces") or []
    tabs = snap.get("tabs") or []
    focused_tab = snap.get("focused_tab_id")
    by_ws = {}
    for t in tabs:  # snapshot order == tab-bar display order; keep it
        by_ws.setdefault(t.get("workspace_id"), []).append(t)
    rows = []  # (kind, payload)
    for w in workspaces:
        rows.append(("ws", w))
        wtabs = by_ws.get(w.get("workspace_id"), [])
        last = len(wtabs)
        for j, t in enumerate(wtabs):
            rows.append(("tab", (t, j == last - 1)))
    return rows, focused_tab


def run(stdscr):
    curses.use_default_colors()
    curses.curs_set(0)
    for idx, fg in ((1, curses.COLOR_RED), (2, curses.COLOR_GREEN),
                    (3, curses.COLOR_YELLOW), (4, curses.COLOR_WHITE)):
        curses.init_pair(idx, fg, -1)
    curses.init_pair(5, curses.COLOR_CYAN, -1)
    stdscr.keypad(True)
    stdscr.timeout(POLL_MS)
    try:
        curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)
    except curses.error:
        pass

    sel = 0    # cursor position in flattened rows
    off = 0    # first visible row (scroll offset)
    while True:
        try:
            snap = snapshot()
            rows, focused_tab = rows_from(snap)
        except Exception:
            rows, focused_tab = None, None

        stdscr.erase()
        h, w = stdscr.getmaxyx()
        if rows is None:
            stdscr.addnstr(0, 0, "herdr: socket down", w - 1,
                           curses.color_pair(1))
            stdscr.refresh()
            key = stdscr.getch()
            if key in (ord("q"), 27):
                return
            continue

        sel = max(0, min(sel, len(rows) - 1))
        view_h = max(1, h - 1)
        # keep the cursor inside the viewport; scroll follows it
        if sel < off:
            off = sel
        elif sel >= off + view_h:
            off = sel - view_h + 1
        off = max(0, min(off, max(0, len(rows) - view_h)))

        for vi, i in enumerate(range(off, min(off + view_h, len(rows)))):
            kind, payload = rows[i]
            line = ""
            color = 0
            attrs = 0
            if kind == "ws":
                line = payload.get("label", "")
                color = curses.color_pair(5) | curses.A_BOLD
            else:
                t, is_last = payload
                glyph, cidx = STATUS.get(t.get("agent_status"), ("\u00b7", 4))
                branch = "\u251c" if not is_last else "\u2514"  # ├ └
                line = "  %s\u2500 %s %s" % (branch, t.get("label", "?"), glyph)
                color = curses.color_pair(cidx)
                if t.get("tab_id") == focused_tab:
                    attrs = curses.A_BOLD
                    line = "\u25b6 " + line[2:]
            if i == sel:
                attrs |= curses.A_REVERSE
            try:
                stdscr.addnstr(vi, 0, line[:w - 1], w - 1, color | attrs)
            except curses.error:
                pass

        # scroll hint when there is more below the viewport
        if len(rows) > off + view_h and h > 1:
            try:
                stdscr.addnstr(h - 1, 0, "\u00b7\u00b7\u00b7", w - 1,
                               curses.color_pair(4) | curses.A_DIM)
            except curses.error:
                pass
        stdscr.refresh()

        key = stdscr.getch()
        if key in (ord("q"), 27):
            return
        elif key in (curses.KEY_DOWN, ord("j")):
            sel = min(sel + 1, max(0, len(rows) - 1))
        elif key in (curses.KEY_UP, ord("k")):
            sel = max(sel - 1, 0)
        elif key == curses.KEY_NPAGE:  # PgDn
            sel = min(sel + view_h, max(0, len(rows) - 1))
        elif key == curses.KEY_PPAGE:  # PgUp
            sel = max(sel - view_h, 0)
        elif key == curses.KEY_MOUSE:
            try:
                _mid, _mx, my, _mz, bstate = curses.getmouse()
                row_idx = off + my  # screen line -> row under scroll offset
                if 0 <= row_idx < len(rows):
                    sel = row_idx  # click anywhere: cursor follows
                    kind, payload = rows[row_idx]
                    if bstate & curses.BUTTON1_PRESSED and kind == "tab":
                        focus_tab(payload[0].get("tab_id"))
                if bstate & curses.BUTTON4_PRESSED:      # wheel up
                    sel = max(sel - 3, 0)
                elif bstate & (1 << 21):                  # wheel down (BUTTON5)
                    sel = min(sel + 3, max(0, len(rows) - 1))
            except curses.error:
                pass
        elif key in (curses.KEY_ENTER, 10, 13):
            if 0 <= sel < len(rows) and rows[sel][0] == "tab":
                focus_tab(rows[sel][1][0].get("tab_id"))
        elif key == curses.KEY_RESIZE:
            stdscr.erase()


def main():
    try:
        curses.wrapper(run)
    except Exception:
        # Pane surface gone (closed / session ended): exit quietly.
        sys.exit(0)


if __name__ == "__main__":
    main()
