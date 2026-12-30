# Rebuild from scratch

Everything needed to bring this setup back on a new disk or machine, in order: the Arch desktop,
the always-on tmux session, remote access from an iPad, the dev tools and the projects.
For people and AI agents alike. `README.md` covers the dotfiles installer in more detail,
`SHORTCUTS.md` the keybinds.

**This repo is public.** Personal details (host names, keys, tailnet, account links) are deliberately left
out; where one is needed you'll see a placeholder like `<desktop>`. Private notes for AI agents live in
`CLAUDE.md`, which is gitignored: back it up separately if you want to keep it.

Commands starting with `sudo` need a password: run them yourself in a terminal.

---

## 1. Base system (assumed before anything else)

- Arch Linux, UEFI, **rEFInd** bootloader (`/boot/refind_linux.conf`).
- NVIDIA GPU on `nvidia-open-dkms` (+ `nvidia-utils`); DRM modesetting on (the driver's default).
- A normal user with sudo, network working, `git` installed.
- Hardware this was built for: 3 monitors (left portrait 1080p@100, centre ultrawide 3440x1440@180,
  right portrait 1080p@75), ZSA Voyager keyboard. Monitor names are hard-coded: see section 3.

## 2. Dotfiles (desktop, apps, themes)

```bash
git clone https://github.com/carsonmagnuson/dotfiles ~/Documents/Msc/dotfiles
~/Documents/Msc/dotfiles/install.sh
```

The installer (safe to re-run) installs yay, every package in `packages/repo.txt` and `packages/aur.txt`,
stows every package in `packages/stow.txt` into `~`, renders the theme (`rice render gojo`), enables
bluetooth + SDDM, makes zsh the login shell, and prints the manual steps below.

Manual steps after it:

1. **Login screen theme:** `sudo ~/Documents/Msc/dotfiles/extras/sddm-setup.sh`
2. **Wallpapers:** not in the repo; see `packages/wallpapers.md`. Put them in `~/Pictures/wallpapers`.
3. **Neovim:** open `nvim` once and let lazy.nvim install plugins; restart once. Mason needs node (nvm).
4. **tmux plugins:** `git clone https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm`, then `prefix + I`.
5. **Spotify TUI:** run `spotify_player` once and log in (needs your own Spotify client id).
6. **Browser / Discord themes:** `extras/README.md`.
7. Log out, pick **Hyprland** (or i3) at SDDM.

Check: `nix develop -c pytest` in the repo. Tests marked `machine` fail where this computer differs from
the repo (missing package, broken stow link, invalid Hyprland config).

## 3. Machine-specific settings to edit on different hardware

- Monitor names differ per session: X11 `HDMI-0 | DP-0 | DP-2`, Wayland `HDMI-A-1 | DP-1 | DP-2`.
  Edit `hypr/.config/hypr/hyprland.lua` (the `hl.monitor` lines + workspace rules),
  `hypr/.config/hypr/hyprlock.conf` and `i3/.config/i3/display_setup.sh`.
- Key repeat: 250 ms delay, 30/s (`input` block in `hyprland.lua`; `xset r rate` line in the i3 config).

## 4. Always-on tmux session `main`

tmux runs as a systemd **user** service, outside the desktop, so it survives logouts, Hyprland crashes and
reboots, and the iPad can attach even at the login screen. The units are in the `tmux` stow package:
`tmux.service` (starts the server via `~/.config/tmux/boot.sh`, restoring the last tmux-resurrect save and
always leaving a session called `main`) and `tmux-save.timer` (saves every 10 minutes).

```bash
sudo loginctl enable-linger "$USER"          # user services start at boot, without logging in
systemctl --user daemon-reload
systemctl --user enable --now tmux.service tmux-save.timer
tmux attach -t main
```

Don't run `systemctl --user stop tmux` from inside tmux: stopping the service kills the server.
Don't add the **tmux-continuum** plugin: on every config load it runs `systemctl --user disable tmux.service`
(its own boot unit has the same name), which deletes this service. `tmux-save.timer` does the saving instead.
Desktop terminals attach with `Super+Shift+Return` (kitty into `main`).

## 5. Remote access from the iPad

Desktop side (packages `openssh`, `tailscale`, `mosh` are in `packages/repo.txt`):

```bash
# SSH: keys only, no passwords
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\n' | \
  sudo tee /etc/ssh/sshd_config.d/10-keys-only.conf
sudo systemctl enable --now sshd

# Tailscale: private network between your devices, no port forwarding
sudo systemctl enable --now tailscaled
sudo tailscale up                             # opens a login link; use the same account as the iPad
tailscale status                              # note the desktop's name: <desktop>
```

mosh needs nothing else running on the desktop: the client starts `mosh-server` over SSH.
Over Tailscale no firewall changes are needed.

iPad side (**Blink Shell** app; menu names from memory, may differ slightly):

1. Install Tailscale on the iPad and log in with the same account. Check `<desktop>` shows up.
2. In Blink, type `config` at the `blink>` prompt:
   - **Keys:** create a new ed25519 key (e.g. named `ipad`). Copy its public key.
   - **Hosts:** add host `desktop`, HostName `<desktop>` (the Tailscale name), User = your Linux user,
     Key = `ipad`. Under **Mosh**, set the startup command to `tmux new -A -s main`.
   - **Appearance:** font and **font size** (also: pinch to zoom, `Cmd +` / `Cmd -`).
3. On the desktop, append the iPad's public key to `~/.ssh/authorized_keys` (one line).
4. In Blink: `mosh desktop`. You land in tmux session `main`. Accept the host key on first connect and
   compare its fingerprint with `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the desktop.

Notes:
- Panes opened over SSH have no `DISPLAY`; zsh's `_desktop_env` hook (in `.zshrc`, tmux only) fills in
  `DISPLAY`, `WAYLAND_DISPLAY` and `HYPRLAND_INSTANCE_SIGNATURE` so GUI and `hyprctl` commands still work.
- Start Claude Code **inside tmux** so a session can be picked up from the iPad.
- BIOS "restore on AC power loss" (set it on in firmware) brings the machine back after a power cut.

## 5b. TV terminal (Raspberry Pi, works from any network)

A Raspberry Pi plugged into a TV opens the desktop's tmux session `main` full screen. It works at home and
anywhere else with Wi-Fi (or a phone hotspot), keyboard only. Tested on a Pi 4 with Raspberry Pi OS 13
(trixie, labwc desktop, NetworkManager). Placeholders: `<pi-user>`, `<desktop-user>`, `<desktop-ts-ip>`
(the desktop's Tailscale address, `tailscale ip -4`), `<desktop-lan-ip>`, `<home-subnet>` (e.g. `192.168.x.0/24`).

**On the Pi:**

```bash
sudo apt install foot mosh
# Tailscale from its own repo (not in Debian); swap "trixie" for the Pi OS release
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.noarmor.gpg | \
  sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.tailscale-keyring.list | \
  sudo tee /etc/apt/sources.list.d/tailscale.list
sudo apt update && sudo apt install tailscale
sudo systemctl enable --now tailscaled
sudo tailscale up --hostname=pi-tv           # prints a login link; same account as the desktop
```

In the Tailscale admin console, turn on **Disable key expiry** for the Pi and the desktop. Otherwise they
get logged out after ~6 months, and you find out while away from home. (Optional for the iPad.)

NetworkManager settings (files in `/etc/NetworkManager/conf.d/`, then `sudo nmcli general reload conf`):

```ini
# 99-tailscale-unmanaged.conf: keeps tailscale0 out of nmtui. Deactivating it there leaves it down
# with no address: tailscale ping still works but nothing connects, until `systemctl restart tailscaled`.
[keyfile]
unmanaged-devices=interface-name:tailscale0

# 98-wifi-powersave-off.conf: Wi-Fi power saving adds latency (ping 42 -> 5.6 ms off). Applies to all networks.
[connection]
wifi.powersave = 2
```

SSH key from the Pi to the desktop (no passphrase, used only by the Pi):

```bash
ssh-keygen -t ed25519 -N "" -C "pi-tv->desktop" -f ~/.ssh/id_ed25519
```

On the desktop, add its public key to `~/.ssh/authorized_keys`, limited to the home network and Tailscale:

```
from="<home-subnet>,100.64.0.0/10" ssh-ed25519 AAAA... pi-tv->desktop
```

`100.64.0.0/10` is Tailscale's address range: only devices signed into your own Tailscale account have
those addresses. Then from the Pi, `ssh <desktop-user>@<desktop-lan-ip>` and `ssh <desktop-user>@<desktop-ts-ip>`
once each to save the host key (compare the fingerprint with the desktop's).

`~/.local/bin/desktop-tmux` (Tailscale first, then the home address; shows a hint if neither answers):

```sh
#!/bin/sh
TS=<desktop-ts-ip>
LAN=<desktop-lan-ip>
reach() { timeout 3 bash -c "</dev/tcp/$1/22" 2>/dev/null; }
if reach "$TS"; then HOST=$TS
elif reach "$LAN"; then HOST=$LAN
else
  exec foot --fullscreen --title "desktop tmux" sh -c "echo; echo \"  Cannot reach the desktop.\"; echo \"  Super+W: connect to Wi-Fi.  Super+B: browser (for hotel/cafe login pages).\"; echo \"  Then Super+Enter again.  (Press Enter to close.)\"; read x"
fi
exec foot --fullscreen --title "desktop tmux" mosh "<desktop-user>@$HOST" -- tmux new -A -s main
```

`~/.local/bin/wifi-setup`:

```sh
#!/bin/sh
exec foot --fullscreen --title "wifi" sudo nmtui connect
```

`chmod +x` both. Keybinds go inside `<keyboard>` in `~/.config/labwc/rc.xml` (keep `<default/>` so the Pi
OS defaults stay); reload with `pkill -HUP -x labwc`:

```xml
<keybind key="W-Return"><action name="Execute" command="/home/<pi-user>/.local/bin/desktop-tmux"/></keybind>
<keybind key="W-w"><action name="Execute" command="/home/<pi-user>/.local/bin/wifi-setup"/></keybind>
<keybind key="W-b"><action name="Execute" command="brave-browser http://neverssl.com"/></keybind>
```

Also used: `~/.config/foot/foot.ini` with `font=agave Nerd Font:size=22`, `pad=12x12` and the Catppuccin
Macchiato colours (same values as kitty); a `~/Desktop/desktop-tmux.desktop` icon running the launcher. The TV
runs at 3840x2160 @ 30 Hz.

Notes:
- **Wi-Fi passwords must be stored system-wide.** A network first added from the Pi's desktop keeps its
  password in the desktop user's keyring, which `sudo nmtui` can't read ("secrets were required but not
  provided"). Fix: `sudo nmcli con delete "<network>"` then `sudo nmcli --ask dev wifi connect "<network>"`.
  Networks added with Super+W are stored system-wide already.
- Before travelling, save the phone hotspot with Super+W at home.
- If the Pi is lost: remove it in the Tailscale admin console and delete its line from `authorized_keys`.
- tmux resizes to the most recently active client (`window-size latest`), so the desktop's tmux can shrink
  while the TV is attached.

## 6. Dev tools

- **Nix** (package `nix`): `sudo systemctl enable --now nix-daemon`, then enable flakes:
  `mkdir -p ~/.config/nix && echo 'experimental-features = nix-command flakes' >> ~/.config/nix/nix.conf`.
  Projects use `nix develop` for their toolchain.
- **uv** (Python packages per project) comes from each project's flake.
- **Claude Code** (AUR `claude-code`): run `claude` and log in. Its settings, memory and session history
  live in `~/.claude/` (private; not in this repo). Projects keep agent notes in a gitignored `CLAUDE.md`.
- Other languages used: OCaml via opam (`ocaml-lsp-server`), Lean via elan, node via nvm.

## 7. Projects

Folder layout: `~/Documents/Projects/<project>`; idea notes in `~/Documents/Projects/ideas/`.

- **Python projects** (private repos) follow one pattern:
  ```bash
  git clone <private repo url> ~/Documents/Projects/<project>
  cd ~/Documents/Projects/<project>
  nix develop            # the project's toolchain (Python, uv, ruff)
  uv sync                # packages from uv.lock into .venv
  pytest
  ```
  Data downloads and private agent notes (gitignored `CLAUDE.md` / `HANDOFF.md`) are described inside each
  project; back the notes up separately.
- **Project progress bar** (waybar, centre): data in `~/.local/share/progress/projects.json` (private,
  not in the repo); update with `~/.config/waybar/scripts/progress.py set <name> <percent> "<note>"`.

## 8. Private things to back up (not in any repo)

- `~/.ssh/` (keys; never commit), `~/.claude/` (Claude Code memory and history)
- Gitignored notes: `~/Documents/Msc/dotfiles/CLAUDE.md`, each project's `CLAUDE.md` / `HANDOFF.md`
- `~/.local/share/progress/projects.json`, `~/Pictures/wallpapers/`, the Obsidian vault (Obsidian Sync)
- Spotify client id / calendar link (the installer prints where they go)

## 9. Known issues

- **Hyprland memory leak** (0.57.2): grows ~15-25 MB per hour of use, flat when idle; reached 7.3 GB after
  10 days and was OOM-killed on 2026-12-24 (it then restarts in safe mode: `hyprctl dispatch 'hl.dsp.exit()'`
  returns to SDDM). Under investigation; a compressed swap (zram-generator) is the suggested safety net.
- A loose DisplayPort cable once caused a hotplug storm (stutter, dropped mouse input): reseat first.
