#!/bin/bash
# One bar per monitor: "main" on the primary ultrawide, "side" on the rest
polybar-msg cmd quit >/dev/null 2>&1
killall -q polybar
while pgrep -u $UID -x polybar >/dev/null; do sleep 0.1; done
primary=$(xrandr --query | awk '/ connected primary/{print $1}')
for m in $(polybar --list-monitors | cut -d: -f1); do
  if [ "$m" = "$primary" ]; then bar=main; else bar=side; fi
  MONITOR=$m polybar --reload $bar >/tmp/polybar-$m.log 2>&1 &
done
