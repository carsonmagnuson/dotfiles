#!/bin/bash
# Start the tmux server (systemd user service tmux.service, at boot with linger) and bring back
# the last tmux-resurrect save. Always leaves a session "main" for Blink/mosh and kitty to attach to.
set -u
command -v tmux >/dev/null || exit 0
tmux has-session 2>/dev/null && exit 0    # a server is already running: leave it alone

# a lone throwaway session "0": resurrect then restores "from scratch" and removes it afterwards
tmux new-session -d -s 0
restore=$HOME/.tmux/plugins/tmux-resurrect/scripts/restore.sh
if [ -x "$restore" ] && [ -e "$HOME/.local/share/tmux/resurrect/last" ]; then
  "$restore" >/dev/null 2>&1
fi

if ! tmux has-session -t '=main' 2>/dev/null; then
  if tmux has-session -t '=0' 2>/dev/null; then
    tmux rename-session -t '=0' main
  else
    tmux new-session -d -s main
  fi
fi
exit 0
