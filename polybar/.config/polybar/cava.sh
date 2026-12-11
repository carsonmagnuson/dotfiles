#!/bin/bash
# Music visualizer for the bar; prints nothing while audio is silent.
# Exits (and stops cava) as soon as waybar goes away, so restarts don't leak processes.
command -v cava >/dev/null || exit 0
bar=$PPID
exec 3< <(exec cava -p ~/.config/cava/bar.conf)
cpid=$!
trap 'kill $cpid 2>/dev/null' EXIT
trap 'exit' TERM INT HUP PIPE   # bash skips the EXIT trap on an untrapped signal
while true; do
  # time out every 2 s so a dead bar is noticed even while cava is silent
  IFS= read -r -t 2 line <&3; rc=$?
  kill -0 "$bar" 2>/dev/null || exit
  (( rc > 128 )) && continue    # timeout, nothing to print
  (( rc != 0 )) && exit          # cava ended
  if [[ $line =~ ^0+$ ]]; then echo "" || exit; continue; fi
  line=${line//0/▁}; line=${line//1/▂}; line=${line//2/▃}; line=${line//3/▄}
  line=${line//4/▅}; line=${line//5/▆}; line=${line//6/▇}; line=${line//7/█}
  echo "$line" || exit
done
