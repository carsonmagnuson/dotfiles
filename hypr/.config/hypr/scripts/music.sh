#!/bin/bash
# Toggle the spotify_player scratchpad (special:music), starting it first if needed.
hyprctl clients | grep -q 'class: spotify-tui' || { kitty --class spotify-tui -o font_size=12 spotify_player & disown; }
hyprctl dispatch 'hl.dsp.workspace.toggle_special("music")' >/dev/null
