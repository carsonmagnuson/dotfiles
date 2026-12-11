#!/bin/bash
# Wallpaper view (Super+z): every screen switches to an empty workspace and the bars hide, so only the
# wallpaper (and the visualizer) is left. Run again to put every screen back where it was.
# Nothing is moved or closed: windows stay on their workspaces; the empty "wall-<screen>" workspaces
# vanish by themselves once left.
STATE=${XDG_RUNTIME_DIR:-/tmp}/wallview.state
d() { hyprctl dispatch "$1" >/dev/null; }

if [ -s "$STATE" ]; then                                   # back
  focused=$(head -1 "$STATE")
  tail -n +2 "$STATE" | while read -r mon ws; do
    d "hl.dsp.focus({ monitor = \"$mon\" })"
    d "hl.dsp.focus({ workspace = \"$ws\" })"
  done
  d "hl.dsp.focus({ monitor = \"$focused\" })"
  rm -f "$STATE"
  pkill -SIGUSR1 -x waybar                                 # show the bars again
  exit 0
fi

eww close dashboard >/dev/null 2>&1
# first line: focused screen; then "screen workspace" per screen (numbered ones by id, others by name)
hyprctl monitors -j | python3 -I -c '
import json, sys
ms = json.load(sys.stdin)
print(next(m["name"] for m in ms if m["focused"]))
for m in ms:
    w = m["activeWorkspace"]
    print(m["name"], w["id"] if w["id"] > 0 else "name:" + w["name"])' > "$STATE"
tail -n +2 "$STATE" | while read -r mon _; do
  d "hl.dsp.focus({ monitor = \"$mon\" })"
  d "hl.dsp.focus({ workspace = \"name:wall-$mon\" })"
done
d "hl.dsp.focus({ monitor = \"$(head -1 "$STATE")\" })"
pkill -SIGUSR1 -x waybar                                   # hide the bars
