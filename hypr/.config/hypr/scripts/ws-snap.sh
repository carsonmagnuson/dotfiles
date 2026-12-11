#!/bin/bash
# Snapshot whatever workspace each monitor is showing (small JPEGs for the overview).
# Run on every workspace switch (after the slide animation) and before the overview opens.
dir=~/.cache/overview; mkdir -p "$dir"
[ "$1" = now ] || sleep 0.6
pidof hyprlock >/dev/null && exit 0     # never snapshot the lock screen
hyprctl monitors -j | python3 -I -c '
import json, sys
for m in json.load(sys.stdin):
    if m["activeWorkspace"]["id"] > 0: print(m["name"], m["activeWorkspace"]["id"])
' | while read -r mon ws; do
  tmp="$dir/$ws.jpg.$$.tmp"   # per-run name: quick switches run this twice at once
  grim -s 0.25 -t jpeg -q 80 -o "$mon" "$tmp" && mv "$tmp" "$dir/$ws.jpg" || rm -f "$tmp"
done
