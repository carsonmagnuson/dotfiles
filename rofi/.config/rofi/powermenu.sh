#!/bin/bash
# powermenu.sh [suspend|reboot|poweroff] — type to filter, Enter to pick; everything but lock asks for confirmation
opts="  lock\n󰤄  suspend\n  reboot\n  poweroff\n󰍃  exit session"
choice=${1:-$(echo -e "$opts" | rofi -dmenu -i -p "  power" -theme-str 'window {width: 360px;} listview {lines: 5;}')}
confirm() {
  [ "$(printf 'no\nyes' | rofi -dmenu -i -p "$1?" -theme-str 'window {width: 300px;} listview {lines: 2;}')" = yes ]
}
case "$choice" in
  *lock)     betterlockscreen -l dim ;;
  *suspend)  confirm suspend && systemctl suspend ;;
  *reboot)   confirm reboot && systemctl reboot ;;
  *poweroff) confirm poweroff && systemctl poweroff ;;
  *exit*)    confirm 'log out' || exit 0
             if [ -n "$HYPRLAND_INSTANCE_SIGNATURE" ]; then hyprctl dispatch 'hl.dsp.exit()'; else i3-msg exit; fi ;;
esac
