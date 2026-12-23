#!/usr/bin/env python3
"""Open the tab-tree split pane at Herdr boot and pin it to the left edge.

Boot-order tolerant: retries while the server's pane registry warms up.
Targets the leftmost pane of whatever tab is focused after session restore,
then swaps the tree into its slot — so the tree is the left sidebar of the
view the user actually lands in.
"""
import json
import socket
import subprocess
import sys
import time
import os

SOCK = os.path.expanduser("~/.config/herdr/herdr.sock")


def call(method, params={}):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(5)
    s.connect(SOCK)
    s.sendall((json.dumps({"id": "boot-tree", "method": method,
                           "params": params}) + "\n").encode())
    buf = b""
    while b"\n" not in buf:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
    return json.loads(buf.split(b"\n")[0])


def attempt():
    snap = call("session.snapshot")["result"]["snapshot"]
    focused_tab = snap.get("focused_tab_id")
    layout = next((l for l in snap.get("layouts", [])
                   if l.get("tab_id") == focused_tab), None)
    if not layout or not layout.get("panes"):
        return False  # session not restored yet
    leftmost = min(layout["panes"], key=lambda p: p["rect"]["x"])["pane_id"]
    r = call("plugin.pane.open", {
        "plugin_id": "rainbow.herdr-kit",
        "entrypoint": "tree",
        "placement": "split",
        "target_pane_id": leftmost,
        "direction": "right",
        "focus": False,
    })
    if "error" in r:
        message = r["error"].get("message", "")
        if "already" in message.lower():
            return True
        raise RuntimeError(message)
    tree_pane = (r["result"].get("plugin_pane", {})
                           .get("pane", {}).get("pane_id"))
    if tree_pane and tree_pane != leftmost:
        call("pane.swap", {"source_pane_id": tree_pane,
                           "target_pane_id": leftmost})
    return True


def main():
    time.sleep(1.5)
    for _ in range(12):
        try:
            if attempt():
                sys.exit(0)
        except Exception:
            pass  # socket or registry not ready; retry
        time.sleep(1)


if __name__ == "__main__":
    main()
