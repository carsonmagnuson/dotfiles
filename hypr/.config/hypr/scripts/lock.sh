#!/bin/bash
# Lock screen (hypridle's lock_cmd: loginctl lock-session / Super+x / idle / before sleep).
# hyprlock.conf is laid out for the desk: DP-1 is the main screen with the clock and password field.
# On any other screen setup (a laptop) the main screen's widgets go on every screen instead, so
# there is always a password field to type into.
pidof hyprlock >/dev/null && exit 0
CONF=${LOCK_CONF:-$HOME/.config/hypr/hyprlock.conf}
MAIN=${LOCK_MAIN:-DP-1}
mons=$(hyprctl monitors -j | jq -r '.[].name')
grep -qx "$MAIN" <<<"$mons" && exec hyprlock
first=$(head -1 <<<"$mons")
tmp=${XDG_RUNTIME_DIR:-/tmp}/hyprlock.conf
# "monitor =" (empty) means every monitor; the main screen's wallpaper slice becomes this screen's
sed -e "s/^\([[:space:]]*monitor[[:space:]]*=[[:space:]]*\)${MAIN}[[:space:]]*$/\1/" \
    -e "s|/wall/$MAIN\.png|/wall/$first.png|" "$CONF" > "$tmp"
exec hyprlock -c "$tmp"
