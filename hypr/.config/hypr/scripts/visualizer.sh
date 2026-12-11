#!/bin/bash
# Audio visualizer drawn on the wallpaper of the centre screen (behind all windows).
# visualizer.sh         start (no-op if running)
# visualizer.sh toggle  start/stop
#
# The panel is pinned to DP-1, so it dies whenever that output goes away (monitor asleep, cable
# hotplug). This script stays alive and redraws it once DP-1 is back. Killing just cava (as
# `rice` does after a theme switch) makes it restart with the new colours.
OUT=${VIZ_OUTPUT:-DP-1}
RUN=${XDG_RUNTIME_DIR:-/tmp}
LOCK=$RUN/visualizer.lock OFF=$RUN/visualizer.off
CONF=${VIZ_CONF:-$HOME/.config/cava/wall.conf}
CAVA="^cava -p $CONF"                       # (rice kills '^cava -p .*cava/wall.conf' after a switch)

exec 9>"$LOCK"
if ! flock -n 9; then                       # a loop is already running
  [ "$1" = toggle ] && { touch "$OFF"; pkill -f "$CAVA"; }
  exit 0
fi
rm -f "$OFF"
pkill -f "$CAVA"                            # stray panel from an older version of this script

while :; do
  until hyprctl monitors -j | grep -q "\"name\": \"$OUT\""; do sleep "${VIZ_POLL:-3}"; done
  # centre edge + top margin = a strip along the bottom; "bottom" layer sits above
  # the wallpaper (so changing wallpaper can't cover it) and below every window
  kitten panel --edge=center --layer=bottom --margin-top="${VIZ_TOP:-1080}" \
    --output-name="$OUT" --class=visualizer --focus-policy=not-allowed \
    -o background_opacity=0 -o font_size=9 -o cursor_trail=0 \
    cava -p "$CONF" 9>&-
  [ -e "$OFF" ] && { rm -f "$OFF"; exit 0; }
  sleep 1
done
