#!/bin/bash
# Monitors: left portrait (HDMI-0) | ultrawide 180Hz (DP-0) | right portrait (DP-2)
xrandr \
  --output DP-0   --primary --mode 3440x1440 --rate 180 --pos 1080x0 --rotate normal \
  --output HDMI-0 --mode 1920x1080 --rate 100 --rotate left --pos 0x0 \
  --output DP-2   --mode 1920x1080 --rate 74.97 --rotate left --pos 4520x0

# wallpaper: last pick from `wall` (Super+Shift+w)
~/.local/bin/wall --restore

~/.config/polybar/launch.sh &
