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
