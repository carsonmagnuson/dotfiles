#!/bin/bash
# Select a region: it is copied to the clipboard at once, then opens in swappy to annotate/save (Esc in slurp cancels)
# selection box in the active rice theme's colours (falls back to Catppuccin mauve)
pal=~/.config/hypr/rice-colors.lua
get() { sed -n "s/^ *$1 = \"\([0-9a-fA-F]\{6\}\)\".*/\1/p" "$pal" 2>/dev/null; }
accent=$(get mauve); mantle=$(get mantle)
geom=$(slurp -b "${mantle:-1e2030}88" -c "${accent:-c6a0f6}ff" -w 2) || exit 0
# copied to the clipboard straight away; swappy still opens for annotating (Ctrl+C there copies the edit)
tmp=$(mktemp --suffix=.png)
trap 'rm -f "$tmp"' EXIT
grim -g "$geom" "$tmp" || exit 1
wl-copy --type image/png < "$tmp"
notify-send -a screenshot -i "$tmp" -t 2000 "Screenshot copied" 2>/dev/null
swappy -f "$tmp"
