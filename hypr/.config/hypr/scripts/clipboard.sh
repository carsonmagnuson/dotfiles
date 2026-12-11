#!/bin/bash
# Clipboard history picker (cliphist + rofi), Wayland replacement for greenclip.
# Esc must leave the clipboard alone: piping an empty pick into wl-copy would clear it.
pick=$(cliphist list | rofi -dmenu -i -p "clipboard" -display-columns 2) || exit 0
[ -n "$pick" ] || exit 0
printf '%s\n' "$pick" | cliphist decode | wl-copy
