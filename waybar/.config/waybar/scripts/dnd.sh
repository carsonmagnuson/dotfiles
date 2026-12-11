#!/bin/bash
# Do-not-disturb for dunst: "toggle" flips it, otherwise prints waybar JSON
[ "$1" = toggle ] && { dunstctl set-paused toggle; pkill -RTMIN+8 waybar; exit; }
if [ "$(dunstctl is-paused)" = true ]; then
  n=$(dunstctl count waiting)
  echo "{\"text\": \"󰂛${n:+ $n}\", \"class\": \"on\", \"tooltip\": \"Do not disturb ($n waiting)\"}"
else
  echo '{"text": "󰂚", "class": "off", "tooltip": "Notifications on"}'
fi
