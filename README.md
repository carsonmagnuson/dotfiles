# Dotfiles

Arch + i3 (X11) **and** Hyprland (Wayland) side by side, pick one at the login screen. Catppuccin Macchiato everywhere. Managed with GNU Stow: each top-level folder is a package whose contents mirror `~`.

Keybinds: see [SHORTCUTS.md](SHORTCUTS.md).
Rebuilding everything from scratch (tmux service, iPad remote access, dev tools, projects): see [SETUP.md](SETUP.md).

## Install

On a fresh Arch install (or to bring this machine up to date; it's safe to re-run):

```bash
git clone https://github.com/carsonmagnuson/dotfiles ~/Documents/Msc/dotfiles
~/Documents/Msc/dotfiles/install.sh
```

It installs yay and every package in `packages/repo.txt` + `packages/aur.txt`, the tmux plugins, links
every package in `packages/stow.txt` with stow (files already in the way are moved to
`~/dotfiles-backup-<date>/`), generates the themed files (`rice render gojo`), enables bluetooth + sddm,
makes zsh the login shell, and prints what the public repo can't carry (wallpapers: `packages/wallpapers.md`;
calendar link; Spotify client id; monitor names).

## Tests

```bash
nix develop -c pytest          # needs Nix; or install python-pytest and run `pytest`
```

`tests/` covers the calendar parser (time zones, DST, repeats, moved/cancelled events), the theme switcher
(every theme rendered into an empty home), the dashboard's screen choice, the visualizer's restart logic,
the installer (into a throwaway copy), shellcheck/syntax of every script, and no private files in the repo.
Tests marked `machine` check this computer instead: packages installed, stow links in place, wallpapers
present, Hyprland config valid. A failure there means "this machine differs from the repo".

Add a package: put it in `packages/repo.txt` (or `aur.txt` for the AUR). Add a stow package: a new top-level
folder + a line in `packages/stow.txt` (a test fails until both exist).

If stow reports a conflict, an unmanaged file is already there: move it away (or `stow --adopt <pkg>` to pull it into the repo, then check `git diff`).

Remove a package's links with `stow -D -t ~ <pkg>`; re-link after adding files with `stow -R -t ~ <pkg>`.

## Packages

| Package | Links |
|---|---|
| `i3` | `~/.config/i3/` (config, `display_setup.sh` for monitors + wallpaper) |
| `polybar` | `~/.config/polybar/` |
| `rofi` | `~/.config/rofi/` (theme, power menu) |
| `dunst` | `~/.config/dunst/` |
| `picom` | `~/.config/picom.conf` |
| `warpd` | `~/.config/warpd/` |
| `kitty` | `~/.config/kitty/{kitty.conf,current-theme.conf,themes}` |
| `nvim` | `~/.config/nvim/{init.lua,lua,lazy-lock.json}` |
| `zsh` | `~/.zshrc` |
| `starship` | `~/.config/starship.toml` |
| `tmux` | `~/.tmux.conf` |
| `scripts` | `~/.local/bin/{vol,dropdown-term,rice-shot,wall}` (each detects i3 vs Hyprland) |
| `fastfetch` | `~/.config/fastfetch/` |
| `btop` | `~/.config/btop/` (runs on workspace 8) |
| `yazi` | `~/.config/yazi/` (Catppuccin flavor) |
| `lazygit` | `~/.config/lazygit/` |
| `cava` | `~/.config/cava/` (standalone + polybar visualizer) |
| `eww` | `~/.config/eww/` (Super+n dashboard) |
| `lock` | `~/.config/betterlockscreenrc` (image comes from `wall`) |
| `hypr` | `~/.config/hypr/` (`hyprland.lua`, `hyprlock.conf`, `hypridle.conf`, scripts) |
| `waybar` | `~/.config/waybar/` (Hyprland bar, mirrors polybar) |
| `rice` | `~/.config/rice/themes/` — theme definitions for the `rice` switcher (Super+Shift+t) |
| `swaync` | `~/.config/swaync/` notification popups + sidebar for Hyprland (Super+a; `yay -S swaync`). i3 still uses dunst. |
| `nwg-dock` | `~/.config/nwg-dock-hyprland/style.css` + mauve indicator/launcher icons in `~/.local/share/nwg-dock-hyprland/images/` (Hyprland dock, Super+b; `yay -S nwg-dock-hyprland`). Pinned apps live in `~/.cache/nwg-dock-pinned` (right-click an icon to pin/unpin). |
| `spotify-player` | `~/.config/spotify-player/` (Catppuccin theme, Super+Shift+n) |
| `spotify` | `~/.config/spotify-flags.conf` (Spotify app on Wayland) |
| `gtk` | GTK 3/4 `settings.ini`, default cursor |
| `x11` | `~/.Xresources` |

## Neovim

Plugins are managed by lazy.nvim, which bootstraps itself on first launch: open nvim and let it run,
then check `:Lazy` / `:Mason`. The first launch errors briefly until lazy finishes cloning; restart once.

- **ripgrep** is required, or `<leader>fs` (telescope live_grep) silently does nothing.
- **gcc** (base-devel / build-essential) is needed for treesitter to compile parsers.
- **node via nvm** must exist before Mason can install `ts_ls` / prettier: install nvm first, then open nvim.
- **unzip + curl**: Mason needs them to unpack packages.
- **OCaml**: `ocamllsp` comes from opam per switch (`opam install ocaml-lsp-server ocamlformat`), not Mason.
- **Lean**: lean.nvim expects `elan` on PATH; it only loads on `.lean` files.
- **WSL**: apt's neovim is ancient (use `ppa:neovim-ppa/unstable`), and clipboard yank/paste needs
  `win32yank` or `clip.exe` on PATH.

## Not in the repo

- Wallpapers: images live in `~/Pictures/wallpapers`; `wall` restores the last pick at login.
- Browser/Discord themes: see `extras/README.md`.
- Monitor names differ per session: X11 `HDMI-0 | DP-0 | DP-2`, Wayland `HDMI-A-1 | DP-1 | DP-2` (in `hyprland.lua` and `hyprlock.conf`).
- `display_setup.sh` hard-codes this desk's monitors (HDMI-0 | DP-0 | DP-2); edit it on another machine.

## Notes

- tmux: install tpm, then `prefix + I` to fetch plugins:
  `git clone https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm`
- nvim: lazy.nvim bootstraps itself; needs `ripgrep` for live grep.
