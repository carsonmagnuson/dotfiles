#!/bin/bash
cd "$(dirname "$0")/.." || exit 1   # scripts/… paths are relative to the eww config
# toggle.sh [close] — open/close the dashboard on the monitor that has focus
# toggle.sh habits|anki opens straight on that tab (or switches to it if the dashboard is open)
case "$1" in habits) tab=1 ;; anki) tab=2 ;; *) tab=0 ;; esac
open=$(eww active-windows | grep -c dashboard)
if [ "$1" = close ] || { [ "$open" -gt 0 ] && [ $tab = 0 ]; }; then
  eww close dashboard; exit
fi
# calendar: back to this month / today each time the dashboard opens (in the background: may download)
[ "$open" -eq 0 ] && { setsid -f scripts/gcal.py reset >/dev/null 2>&1; }
[ $tab = 1 ] && scripts/dash.py refresh habits
[ $tab = 2 ] && scripts/dash.py refresh anki
# eww's stack ignores its initial :selected, so flip the tab after the window exists
show_tab() { eww update dash_tab=$(( tab == 0 ? 1 : 0 )); eww update dash_tab=$tab; }
[ "$open" -gt 0 ] && { show_tab; exit; }
if [ -n "$HYPRLAND_INSTANCE_SIGNATURE" ]; then
  # the dashboard is 1100px wide: on a portrait screen, open it on the ultrawide instead.
  # eww/GTK number screens differently from Hyprland's ids (which also reshuffle when a monitor
  # reconnects), so pass the monitor's model name, which eww matches reliably
  idx=$(hyprctl monitors -j | python3 -I -c "
import json, sys
ms = json.load(sys.stdin); f = next(m for m in ms if m['focused'])
wide = f if f['transform'] % 2 == 0 else max(ms, key=lambda m: m['width'] * m['height'])
print(wide['model'])")
else
  focused=$(i3-msg -t get_workspaces | python3 -I -c "import json,sys;print([w['output'] for w in json.load(sys.stdin) if w['focused']][0])")
  idx=$(xrandr --listmonitors | awk -v m="$focused" 'NR>1 && $NF==m {sub(":","",$1); print $1}')
fi
eww open dashboard --screen "${idx:-0}"
show_tab
