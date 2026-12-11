#!/bin/bash
# Night light (hyprsunset): "toggle" forces it on/off until the next scheduled switch,
# otherwise prints waybar JSON. Schedule lives in ~/.config/hypr/hyprsunset.conf.
state=~/.cache/nightlight
if [ "$1" = toggle ]; then
  if [ "$(cat $state 2>/dev/null)" = on ]; then hyprctl hyprsunset identity >/dev/null; echo off > $state
  else hyprctl hyprsunset temperature 4000 >/dev/null; echo on > $state; fi
  pkill -RTMIN+9 waybar; exit
fi
pgrep -x hyprsunset >/dev/null || { echo '{"text": "", "tooltip": "hyprsunset not running"}'; exit; }
if [ "$(cat $state 2>/dev/null)" = on ]; then
  echo '{"text": "󰖔", "class": "on", "tooltip": "Night light on (click to turn off)"}'
else
  echo '{"text": "󰖙", "class": "off", "tooltip": "Night light off (click to turn on)"}'
fi
