#!/bin/bash
# Text for hyprlock labels: lock-info.sh weather|music
case "$1" in
  weather)
    python3 -I - <<'PY'
import json, os
try:
    d = json.load(open(os.path.expanduser("~/.cache/waybar-weather.json")))
    c = d["current"]; code = c["weather_code"]
    desc = ("Clear" if code == 0 else "Partly cloudy" if code in (1, 2) else "Overcast" if code == 3 else
            "Fog" if code in (45, 48) else "Snow" if 71 <= code <= 86 and code not in (80, 81, 82) else
            "Thunderstorm" if code >= 95 else "Rain")
    night = not c.get("is_day", 1)
    icon = {"Clear": "󰖔" if night else "󰖙", "Partly cloudy": "󰼱" if night else "󰖕", "Overcast": "󰖐",
            "Fog": "󰖑", "Snow": "󰖘", "Thunderstorm": "󰖓", "Rain": "󰖗"}[desc]
    place = d.get("place", "").split(",")[0]
    print(f"{icon}  {round(c['temperature_2m'])}°F  {desc}" + (f"  ·  {place}" if place else ""))
except Exception:
    print("")
PY
    ;;
  music)
    s=$(playerctl status 2>/dev/null) || { echo ""; exit; }
    [ "$s" = Stopped ] && { echo ""; exit; }
    icon=󰏤; [ "$s" = Playing ] && icon=󰐊
    echo "$icon  $(playerctl metadata --format '{{title}} — {{artist}}' 2>/dev/null | cut -c1-60)"
    ;;
esac
