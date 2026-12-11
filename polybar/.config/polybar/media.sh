#!/bin/bash
# Now playing (empty when nothing is playing)
status=$(playerctl status 2>/dev/null) || { echo ""; exit; }
[ "$status" = "Stopped" ] && { echo ""; exit; }
icon="󰏤"; [ "$status" = "Playing" ] && icon="󰐊"
title=$(playerctl metadata --format '{{artist}} - {{title}}' 2>/dev/null | cut -c1-40)
echo "%{F#F5BDE6}$icon%{F-} $title"
