#!/bin/bash
# Follow the current track's cover art; print a local file path eww can display.
# Loops: playerctl --follow exits if playerctld restarts, and eww wouldn't restart this listener.
out=~/.cache/eww; mkdir -p "$out"
while :; do
  playerctl --follow metadata --format '{{ mpris:artUrl }}' 2>/dev/null | while read -r url; do
    case "$url" in
      file://*) echo "${url#file://}" ;;
      http*)    f="$out/cover-$(echo "$url" | md5sum | cut -c1-12).jpg"
                # temp name first, so a cut-off download is never shown (or kept) as the cover
                [ -f "$f" ] || { curl -sfL -o "$f.part" "$url" && mv "$f.part" "$f"; } || rm -f "$f.part"
                echo "$f" ;;
      *)        echo "" ;;
    esac
  done
  sleep 2
done
