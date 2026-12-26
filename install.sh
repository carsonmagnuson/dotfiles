#!/bin/bash
# Set up this desktop on a fresh Arch install (or bring an existing one up to date). Safe to re-run.
#
#   git clone https://github.com/carsonmagnuson/dotfiles ~/Documents/Msc/dotfiles
#   ~/Documents/Msc/dotfiles/install.sh
#
# Steps: yay -> packages (packages/*.txt) -> tmux plugins -> stow links (packages/stow.txt; files in
# the way are moved to ~/dotfiles-backup-<date>/) -> themed files (`rice render gojo`) -> services ->
# zsh as login shell -> checklist of things that can't live in a public repo.
# Env: SKIP_PACKAGES=1 skips yay/pacman, SKIP_SUDO=1 skips everything needing sudo,
#      SKIP_NET=1 skips downloads, TARGET=<dir> links into <dir> instead of ~ (the tests use these).
set -euo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TARGET=${TARGET:-$HOME}
BACKUP="$TARGET/dotfiles-backup-$(date +%Y%m%d-%H%M%S)"
step() { printf '\n\033[1;35m==> %s\033[0m\n' "$*"; }
list() { sed 's/#.*//; s/[[:space:]]//g; /^$/d' "$REPO/packages/$1"; }

if [ -z "${SKIP_PACKAGES:-}" ] && [ -z "${SKIP_SUDO:-}" ]; then
  step "packages"
  if ! command -v yay >/dev/null; then
    sudo pacman -S --needed --noconfirm git base-devel
    tmp=$(mktemp -d)
    git clone https://aur.archlinux.org/yay-bin.git "$tmp/yay-bin"
    (cd "$tmp/yay-bin" && makepkg -si --noconfirm)
    rm -rf "$tmp"
  fi
  mapfile -t pkgs < <(list repo.txt; list aur.txt)
  yay -S --needed "${pkgs[@]}"
fi

step "tmux plugins"
if [ -z "${SKIP_NET:-}" ] && [ ! -d "$TARGET/.tmux/plugins/tpm" ]; then
  git clone --depth 1 https://github.com/tmux-plugins/tpm "$TARGET/.tmux/plugins/tpm"
fi
[ "$TARGET" = "$HOME" ] && [ -d "$TARGET/.tmux/plugins/tpm" ] && command -v tmux >/dev/null && "$TARGET/.tmux/plugins/tpm/bin/install_plugins" >/dev/null || true

step "links (stow)"
mapfile -t stows < <(list stow.txt)
mkdir -p "$TARGET/.config" "$TARGET/.local/bin" "$TARGET/.local/share" "$TARGET/.local/state"
# anything already in the way (a distro default .zshrc, an old config) is moved aside, not overwritten
conflicts=$({ stow -n -d "$REPO" -t "$TARGET" "${stows[@]}" 2>&1 || true; } |
  sed -nE 's/.*existing target (is not owned by stow|is neither a link nor a directory|is not a link): (.+)$/\2/p;
           s/.* over existing target (.+) since .*/\1/p' | sort -u)
if [ -n "$conflicts" ]; then
  while IFS= read -r f; do
    mkdir -p "$BACKUP/$(dirname "$f")"
    mv "$TARGET/$f" "$BACKUP/$f"
    echo "moved aside: ~/$f"
  done <<< "$conflicts"
  echo "(originals are in $BACKUP)"
fi
stow -R -d "$REPO" -t "$TARGET" "${stows[@]}"

step "themed config files"
HOME="$TARGET" python3 "$REPO/scripts/.local/bin/rice" render "$(cat "$TARGET/.local/state/rice/current" 2>/dev/null || echo gojo)"

if [ -z "${SKIP_SUDO:-}" ]; then
  step "services + shell"
  sudo systemctl enable bluetooth.service
  # networking: NetworkManager drives the Wi-Fi tray; don't fight another network manager
  if systemctl is-enabled -q systemd-networkd.service 2>/dev/null; then
    echo "  systemd-networkd is enabled: leaving networking alone (the Wi-Fi tray needs NetworkManager)"
  else
    sudo systemctl enable NetworkManager.service
  fi
  # login screen: enabling fails if another display manager owns display-manager.service
  sudo systemctl enable sddm.service ||
    echo "  couldn't enable sddm: disable the current display manager first (systemctl disable gdm, ...)"
  [ "$(getent passwd "$USER" | cut -d: -f7)" = /usr/bin/zsh ] || chsh -s /usr/bin/zsh
  # tmux server at boot (linger: user services start without a desktop login), restored from the
  # last save, plus a save every 10 minutes
  loginctl enable-linger "$USER" || sudo loginctl enable-linger "$USER"
  systemctl --user daemon-reload && systemctl --user enable tmux.service tmux-save.timer ||
    echo "  couldn't enable the tmux user services (no user systemd?)"
fi

step "done. Things the public repo can't carry:"
cat <<MSG
  - wallpapers the themes use: ~/Pictures/wallpapers/ (see packages/wallpapers.md)
  - weather location: ~/.local/share/weather/location  ("LAT LON Place", e.g. "40.71 -74.01 New York")
  - Google Calendar secret iCal link(s): ~/.local/share/gcal/urls
  - Spotify developer app client id: ~/.local/share/spotify-player/client_id, then log in
  - themed login screen: sudo $REPO/extras/sddm-setup.sh
  - monitors: hypr/.config/hypr/hyprland.lua names this desk's outputs (DP-1 etc.); check
    \`hyprctl monitors\` on new hardware
  - Obsidian vault + Sync, AnkiConnect add-on, browser themes (extras/README.md)
  Then check everything: cd $REPO && nix develop -c pytest
MSG
