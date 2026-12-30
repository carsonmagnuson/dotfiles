# Shortcuts

`Super` = Windows/mod key. Theme everywhere: Catppuccin Macchiato.

## Monitors & workspaces

| Monitor | Workspaces |
|---|---|
| Left portrait (HDMI-0) | 5 6 7 |
| Centre ultrawide (DP-0) | 1 2 3 4 |
| Right portrait (DP-2) | 8 9 10 |

| Key | Action |
|---|---|
| `Super+1…0` | Go to workspace (press again to bounce back) |
| `Super+Shift+1…0` | Move window to workspace |
| `Super+,` / `Super+.` | Focus monitor left / right |
| `Super+Shift+,` / `Super+Shift+.` | Move window to monitor left / right |
| `Super+Ctrl+,` / `Super+Ctrl+.` | Move whole workspace to monitor left / right |

Discord/Vesktop always opens on workspace 5. btop starts on workspace 8 at login.

## Windows

| Key | Action |
|---|---|
| `Super+h/j/k/l` | Focus left / down / up / right |
| `Super+Shift+h/j/k/l` | Move window |
| `Super+r` | Resize mode → `hjkl` (Shift = bigger steps), `Esc` to leave |
| `Super+f` | Fullscreen |
| `Super+Shift+q` | Close window |
| `Super+Shift+Space` | Toggle floating |
| `Super+Alt+Space` | Switch focus between tiled / floating |
| `Super+w` / `Super+s` / `Super+e` | Tabbed / stacked / split layout |
| `Super+;` / `Super+Shift+v` | Force horizontal / vertical split (autotiling usually decides) |
| `Super+a` | Focus parent container |
| `Super+Shift+-` / `Super+-` | Send to / show scratchpad |

## Launchers (rofi)

Inside rofi: type to fuzzy-search, `Ctrl+j/k` or `Ctrl+n/p` to move, `Tab` to switch mode, `Esc` to close.

| Key | Action |
|---|---|
| `Super+d` or `Super+Space` | App launcher |
| `Super+Tab` | Switch to any open window |
| `Super+v` | Clipboard history (greenclip) |
| `Super+c` | Calculator |
| `Super+x` | Lock screen (also locks after 10 min idle and before suspend) |
| `Super+Escape` | Power menu: lock, suspend, reboot, poweroff, exit (asks to confirm all but lock) |
| `` Super+` `` | Dropdown terminal (toggle) |
| `Super+Return` | Terminal (kitty) |
| `Super+Shift+Return` | Terminal attached to tmux session `main` (same session as the iPad) |

## Apps

| Key | App |
|---|---|
| `Super+Shift+b` | Brave |
| `Super+Shift+d` | Discord |
| `Super+Shift+o` | Obsidian |
| `Super+Shift+y` | VS Code |
| `Super+Shift+s` | Screenshot (flameshot) |
| `Super+Shift+w` | Wallpaper picker (spans one image across all monitors) |
| `Super+Shift+f` | File manager (yazi) |
| `Super+Shift+g` | Git UI (lazygit) |
| `Super+Shift+m` | Re-open the btop system monitor if you closed it |
| `Super+n` (or click the bar clock) | Dashboard: clock, music, volume, stats, calendar, power (press again to close) |

## Mouse from the keyboard (warpd)

| Key | Mode |
|---|---|
| `Super+u` | **Hint mode**: labels appear, type one to click there |
| `Super+i` | **Normal mode**: drive the cursor like vim |
| `Super+g` | **Grid mode**: halve the screen until you land on target |

Normal mode keys:

| Key | Action |
|---|---|
| `h j k l` | Move cursor (hold `a` = faster, `d` = slower) |
| `H` / `L` / `0` / `$` | Jump to top / bottom / left edge / right edge |
| `m` `,` `.` | Left / middle / right click (stay in mode) |
| `n` `-` `/` | Left / middle / right click and exit |
| `e` / `r` | Scroll down / up |
| `v` | Drag (visual) mode, then `c` to copy and exit |
| `x` / `g` / `s` | Switch to hint / grid / screen select |
| `;` | Hint history |
| `Esc` | Exit |

Tip: put mouse keys on a Voyager layer in Oryx as a backup.

## Browser (Vimium in Brave)

| Key | Action |
|---|---|
| `f` / `F` | Link hints: open here / in new tab |
| `j` / `k` | Scroll down / up (`d` / `u` = half page) |
| `gg` / `G` | Top / bottom |
| `H` / `L` | Back / forward |
| `J` / `K` | Previous / next tab |
| `o` / `O` | Open URL, bookmark or history (here / new tab) |
| `T` | Search open tabs |
| `t` / `x` / `X` | New tab / close tab / restore tab |
| `/` then `n` / `N` | Find on page, next / previous match |
| `yy` | Copy page URL |
| `gi` | Focus first text input |
| `i` | Insert mode (pass keys to page), `Esc` to leave |
| `?` | Show all Vimium shortcuts |

## tmux

Prefix = `Ctrl+b`. Press it, let go, then the key.

Session `main` starts at boot (even before you log in) with the windows from the last save; a save runs every 10 minutes and at shutdown. `Super+Shift+Return` opens kitty attached to it; elsewhere (Blink) use `tmux new -A -s main`.

| Key | Action |
|---|---|
| `prefix c` | New window |
| `prefix n` / `prefix p` / `prefix 0…9` | Next / previous / jump to window |
| `prefix ,` | Rename window |
| `prefix %` / `prefix "` | Split side-by-side / top-bottom (opens in current directory) |
| `Ctrl+h/j/k/l` | Move between panes **and** nvim splits (no prefix, vim-tmux-navigator) |
| `prefix z` | Zoom pane to full window (toggle) |
| `prefix x` / `prefix &` | Kill pane / kill window |
| `prefix Space` | Cycle pane layouts |
| `prefix {` / `prefix }` | Swap pane with previous / next |
| `prefix d` | Detach (session keeps running; `tmux a` to reattach) |
| `prefix s` / `prefix w` | Pick session / pick window from a tree |
| `prefix $` | Rename session |
| `prefix [` | Copy mode: move with vim keys, `v` select, `y` copy, `q` quit |
| `prefix ]` | Paste tmux's latest copy (also gets nvim yanks) |
| `prefix Ctrl+←/→/↑/↓` | Resize pane 1 cell (repeatable); `prefix Alt+arrow` = 5 cells |
| nvim `y` inside tmux | Copies to the attached terminal's clipboard (OSC 52; works from Blink on the iPad) |
| `prefix Ctrl+l` | Clear the screen (plain `Ctrl+l` moves to the right pane) |
| `prefix r` | Reload `~/.tmux.conf` |
| `prefix Ctrl+s` / `prefix Ctrl+r` | Save / restore all sessions (also autosaved every 15 min) |
| `prefix I` / `prefix U` | Install / update tmux plugins |

## Media & volume

| Key | Action |
|---|---|
| Media keys | Volume / mute / play-pause / next / previous |
| `Super+F10` / `F11` / `F12` | Mute / volume down / volume up |
| `Super+p` | Play / pause |
| `Super+Shift+]` / `Super+Shift+[` | Next / previous track (any player: Spotify, spotify_player, browser) |

## Session

| Key | Action |
|---|---|
| `Super+Shift+c` | Reload i3 config |
| `Super+Shift+r` | Restart i3 in place (keeps windows) |
| `Super+Shift+e` | Power menu |

## Hyprland differences

Everything above works the same in Hyprland, except:

| Key | i3 | Hyprland |
|---|---|---|
| `Super+w` | Tabbed layout | Turn window into a tab group (toggle) |
| `Super+[` / `Super+]` | — | Previous / next tab in a group |
| `Super+s` / `Super+a` / `Super+;` | Stacked / parent / split | Not used (dwindle splits automatically) |
| `Super+e` | Toggle split | Flip split direction of the focused pair |
| `Super+m` | — | Maximize (keeps bar and gaps) |
| `Super+Shift+p` | — | Play / pause (`Super+p` pins a floating window) |
| `Super+Alt+Space` | Focus tiled/floating | Cycle through floating windows |
| `Super+Shift+s` / `Print` | flameshot | Region screenshot: **copied to the clipboard straight away**, then opens in swappy to annotate or save (Esc closes it) |
| `Super+v` | greenclip | cliphist (same rofi picker) |
| `Super+Shift+r` | Restart i3 | — (`Super+Shift+c` reloads; most changes apply on save anyway) |
| `Super+o` | — | **Overview**: grid of all 10 workspaces with snapshots; arrows/type to pick, `Enter` to jump |
| `Super+z` | — | **Wallpaper view**: every screen goes empty and the bars hide, to admire the wallpaper; `Super+z` again puts everything back |
| `Super+Shift+v` | — | Toggle the audio visualizer on the centre wallpaper |
| `Super+a` | — | Notification sidebar (swaync): quick buttons, now playing, volume, history. Right-click the bell = do not disturb, middle-click = clear |
| `Super+Ctrl+a` | — | Clear all notifications |
| `Super+Shift+t` | — | Theme picker (`rice`): Gojo / Mahoraga / Megumi / Wanderer. Switches wallpaper, colours everywhere, lock-screen kanji, dashboard avatar |
| `Super+n` home tab | — | Month calendar has a dot per Google Calendar event; click a day to list it, ‹ › change month, click the title for today |
| `Super+u` | — | Habits: tick off today's habits (also add / remove habits) |
| `Super+Shift+u` | — | Dashboard on the habits tab (heatmaps). The dashboard (`Super+n`) also has an anki tab |
| `Super+t` | — | Layouts menu: pick *work* / *chill* to open or gather their apps onto their screens; pick again to close what it opened. Edit `~/.config/hypr/layouts.json` |
| `Super+b` | — | Show / hide the dock (it also slides up when the mouse touches the bottom of the centre screen) |
| `Super+Shift+n` | — | Music: spotify_player (terminal Spotify with album art) as a floating scratchpad (toggle) |
| `Super+drag` / `Super+right-drag` | Move floating | Move / resize any window |

Bar icons (Hyprland, centre screen):

| Icon | Click |
|---|---|
| Weather (next to clock) | Hover for 3-day forecast; click opens the NWS forecast |
| Coffee | Caffeine: stop auto-lock/sleep while it's lit |
| Bell | Do-not-disturb (red = on); right-click re-shows the last notification |
| Sun / moon | Night light on/off (also switches itself on at 17:30 and off at 07:00) |

Stuck in resize mode or something broken: `Ctrl+Alt+F3` for a TTY, log in, `pkill Hyprland`, then pick i3 at the login screen.

## nvim

Leader = `Space`.

| Key | Action |
|---|---|
| `Space f` | Format file (ruff for Python) |
| `Space hh` | Harpoon: mark current file |
| `Space hm` | Harpoon: menu of marks (`dd` to remove, reorder lines, `Enter` to open) |
| `Space ha` / `hs` / `hd` | Harpoon: jump to mark 1 / 2 / 3 |
| `Space hn` / `hp` | Harpoon: next / previous mark |
| `Space pv` | File tree (nvim-tree) at the current file; `Ctrl+h/j/k/l` leave it like any split |
| `i` in the file tree | File info popup (nvim-tree's default `Ctrl+k`, moved so `Ctrl+k` navigates) |

## Shell (zsh)

| Key / command | Action |
|---|---|
| `Ctrl+Space` or `→` | Accept autosuggestion |
| `Ctrl+r` | Fuzzy history search (fzf) |
| `Ctrl+t` / `Alt+c` | Fuzzy-insert file path / cd into directory |
| `Esc` | Vi normal mode (prompt turns `❮`) |
| `Esc` in Python REPL / bash | Same vi keys via `~/.inputrc` (prompt starts `:` in normal mode, `+` in insert) |
| `z <part of dir>` | Jump to a frequently used directory (zoxide) |
| `ll` / `lt` | Long listing with git status / tree view |
| `y` | yazi; quitting with `q` leaves you in the directory you browsed to |
| `lg` | lazygit |
| `wall <image>` | Set wallpaper (`wall -f` fills each monitor separately) |
| `rice-shot` | Screenshot each monitor into `/tmp/rice-shots` |

## Where things live

| What | File |
|---|---|
| i3 | `~/.config/i3/config`, monitors + wallpaper in `~/.config/i3/display_setup.sh` |
| Hyprland | `~/.config/hypr/hyprland.lua`, lock `hyprlock.conf`, idle `hypridle.conf` |
| Bar | `~/.config/polybar/config.ini` (i3), `~/.config/waybar/` (Hyprland) |
| Project progress (bar, next to the weather; Hyprland) | data `~/.local/share/progress/projects.json`; `~/.config/waybar/scripts/progress.py set NAME PERCENT [NOTE]` updates it; hover = details, click = open the project |
| Launcher | `~/.config/rofi/config.rasi`, `~/.config/rofi/powermenu.sh` |
| Notifications | `~/.config/dunst/dunstrc` |
| Compositor | `~/.config/picom.conf` |
| Keyboard mouse | `~/.config/warpd/config` |
| Prompt | `~/.config/starship.toml` |
| Wallpapers | `~/Pictures/wallpapers` (pick with `Super+Shift+w`; last choice in `~/.cache/wall/current`) |
| Helper scripts | `~/.local/bin/` (`vol`, `dropdown-term`, `rice-shot`, `wall`) |
| Browser / Discord theming | `extras/` in this repo |

## spotify_player (Super+Shift+n in Hyprland, `spotify_player` anywhere)

| Key | Action |
|---|---|
| `Space` | Play / pause |
| `n` / `p` | Next / previous track |
| `+` / `-` | Volume up / down |
| `/` | Search the current list (`Enter` to play) |
| `g l` / `g s` / `l` | Go to library / search page / lyrics |
| `g space` | Go to what's playing now (album/playlist) |
| `u p` | Browse your playlists |
| `a` | Actions on the current track (like, add to playlist, go to artist…) |
| `j` / `k`, `Enter` | Move, play/open the selected item |
| `?` | Show all keybinds |
| `Esc` / `q` | Close popup / quit |

Spotify desktop app opens on workspace 6. Track changes pop a notification with the cover (`music-notify`).

## Bluetooth

Bar icon 󰂯: click opens `bluetui` (pair/connect with the keyboard), right-click turns Bluetooth on/off.
Also a button in the notification sidebar (`Super+a`). Paired speakers reconnect on their own when switched on.

## TV terminal (Raspberry Pi)

| Keys | Action |
|---|---|
| `Super+Enter` | Desktop tmux `main`, full screen (Tailscale first, then home network) |
| `Super+W` | Wi-Fi picker (`nmtui`): arrows, Enter, type password, Esc |
| `Super+B` | Brave on a page that triggers hotel/cafe login screens |
| `Ctrl+Alt+T` | Terminal on the Pi itself (Pi OS default) |
| `Ctrl+=` / `Ctrl+-` | Bigger / smaller font in the TV terminal (foot) |
