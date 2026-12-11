#!/bin/bash
# Mac-style dock on the ultrawide: hidden until the pointer hits the bottom edge.
# dock.sh         start (no-op if running)
# dock.sh toggle  show/hide it from the keyboard (Super+b)
running() { pgrep -f '^nwg-dock-hyprland' >/dev/null; }
if [ "$1" = toggle ] && running; then pkill -RTMIN+1 -f '^nwg-dock-hyprland'; exit; fi
running && exit 0
# the ultrawide if it's connected, otherwise the focused screen (a laptop)
OUT=${DOCK_OUTPUT:-DP-1}
hyprctl monitors -j | jq -e --arg o "$OUT" 'any(.[]; .name == $o)' >/dev/null ||
  OUT=$(hyprctl monitors -j | jq -r 'map(select(.focused))[0].name // .[0].name')
exec nwg-dock-hyprland -d -hd 0 -o "$OUT" -i 44 -mb 10 -l overlay \
  -c "rofi -show drun" -iw special -g "dropdown btop-mon visualizer"
