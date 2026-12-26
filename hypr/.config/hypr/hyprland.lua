-- Hyprland 0.57 — port of the i3 setup. Catppuccin Macchiato, keyboard-first.
-- Same keys as i3 wherever possible; see SHORTCUTS.md. Reload: Super+Shift+c.

local terminal = "kitty"
local mod      = "SUPER"
local scripts  = os.getenv("HOME") .. "/.config/hypr/scripts"

-- ── Monitors ──────────────────────────────────────────────────────
-- left portrait | ultrawide 180Hz | right portrait (positions use rotated sizes)
-- transform 1 = rotated 90° counter-clockwise, same as xrandr "--rotate left".
-- If a portrait screen comes up upside down, change its 1 to 3.
hl.monitor({ output = "HDMI-A-1", mode = "1920x1080@100",   position = "0x0",    scale = 1, transform = 1 })
hl.monitor({ output = "DP-1",     mode = "3440x1440@180",   position = "1080x0", scale = 1 })
hl.monitor({ output = "DP-2",     mode = "1920x1080@74.97", position = "4520x0", scale = 1, transform = 1 })
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })

-- ── Environment (NVIDIA + Wayland-native apps) ────────────────────
hl.env("LIBVA_DRIVER_NAME", "nvidia")
hl.env("__GLX_VENDOR_LIBRARY_NAME", "nvidia")
hl.env("ELECTRON_OZONE_PLATFORM_HINT", "auto")   -- Obsidian, Vesktop, VS Code
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
hl.env("XCURSOR_THEME", "Bibata-Modern-Ice")
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")

-- ── Autostart ─────────────────────────────────────────────────────
hl.on("hyprland.start", function()
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE")
    hl.exec_cmd("~/.local/bin/wall --restore")
    hl.exec_cmd("waybar")
    hl.exec_cmd("swaync")   -- notifications + sidebar (Super+a); i3 keeps dunst
    hl.exec_cmd("hypridle")
    hl.exec_cmd("hyprsunset")
    hl.exec_cmd("systemctl --user start hyprpolkitagent")
    hl.exec_cmd("wl-paste --type text --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")
    hl.exec_cmd("nm-applet")
    hl.exec_cmd("eww daemon")
    hl.exec_cmd("warpd")
    hl.exec_cmd("kitty --class btop-mon -o font_size=11 btop")
    hl.exec_cmd(scripts .. "/visualizer.sh")
    hl.exec_cmd("kitty --class dropdown")
    hl.exec_cmd("~/.local/bin/music-notify")
    hl.exec_cmd(scripts .. "/dock.sh")
    hl.exec_cmd("~/.local/bin/layouts --login")   -- set "login" in layouts.json to auto-open a layout
end)

-- ── Look ──────────────────────────────────────────────────────────
-- ── Colours: palette of the active `rice` theme (rice-colors.lua, generated), Catppuccin Macchiato fallback ──
local C = { mauve = "c6a0f6", blue = "8aadf4", lavender = "b7bdf8", pink = "f5bde6", peach = "f5a97f",
            surface0 = "363a4f", mantle = "1e2030", crust = "181926", text = "cad3f5", shadow = "11111b" }
do
    local ok, t = pcall(dofile, os.getenv("HOME") .. "/.config/hypr/rice-colors.lua")
    if ok and type(t) == "table" then for k, v in pairs(t) do C[k] = v end end
end
local function col(name, alpha) return "rgba(" .. C[name] .. (alpha or "ff") .. ")" end

hl.config({
    general = {
        gaps_in  = 6,
        gaps_out = 12,
        border_size = 2,
        col = {
            active_border   = { colors = { col("mauve"), col("blue"), col("lavender") }, angle = 45 },
            inactive_border = col("surface0", "cc"),
        },
        resize_on_border = true,
        layout = "dwindle",
    },
    decoration = {
        rounding = 10,
        rounding_power = 2.5,
        active_opacity   = 1.0,
        inactive_opacity = 0.93,
        dim_inactive = true,
        dim_strength = 0.12,
        shadow = {
            enabled = true,
            range = 18,
            render_power = 3,
            color = col("mauve", "44"),           -- faint mauve halo on the focused window
            color_inactive = col("shadow", "99"),
        },
        blur = {
            enabled = true,
            size = 3,          -- light frost: the wallpaper/visualizer stays readable through terminals
            passes = 2,
            vibrancy = 0.2,
            noise = 0.02,
            popups = true,
        },
        -- experimental: windows wobble a little while you drag/resize them
        wobble = { enabled = true, intensity = 0.12 },
    },
    animations = { enabled = true },
})

hl.curve("easeOutQuint", { type = "bezier", points = { {0.23, 1}, {0.32, 1} } })
hl.curve("almostLinear", { type = "bezier", points = { {0.5, 0.5}, {0.75, 1} } })
hl.curve("linear",       { type = "bezier", points = { {0, 0}, {1, 1} } })
hl.curve("quick",        { type = "bezier", points = { {0.15, 0}, {0.1, 1} } })
hl.curve("easy",         { type = "spring", mass = 1, stiffness = 238.1191, damping = 24.21279333 })

hl.animation({ leaf = "global",        enabled = true, speed = 10,   bezier = "default" })
hl.animation({ leaf = "border",        enabled = true, speed = 5.39, bezier = "easeOutQuint" })
hl.animation({ leaf = "borderangle",   enabled = true, speed = 60,   bezier = "linear", style = "loop" })  -- rotating gradient (measured: no extra GPU power vs "once"; idle floor ~50 W is 3 high-refresh monitors)
hl.animation({ leaf = "windows",       enabled = true, speed = 4.79, spring = "easy" })
hl.animation({ leaf = "windowsIn",     enabled = true, speed = 4.1,  spring = "easy",   style = "popin 87%" })
hl.animation({ leaf = "windowsOut",    enabled = true, speed = 1.49, bezier = "linear", style = "popin 87%" })
hl.animation({ leaf = "fadeIn",        enabled = true, speed = 1.73, bezier = "almostLinear" })
hl.animation({ leaf = "fadeOut",       enabled = true, speed = 1.46, bezier = "almostLinear" })
hl.animation({ leaf = "fade",          enabled = true, speed = 3.03, bezier = "quick" })
hl.animation({ leaf = "layers",        enabled = true, speed = 3.81, bezier = "easeOutQuint" })
hl.animation({ leaf = "layersIn",      enabled = true, speed = 4,    bezier = "easeOutQuint", style = "fade" })
hl.animation({ leaf = "layersOut",     enabled = true, speed = 1.5,  bezier = "linear",       style = "fade" })
hl.animation({ leaf = "workspaces",    enabled = true, speed = 3,    bezier = "easeOutQuint", style = "slidevert" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 3, bezier = "easeOutQuint", style = "slidevert" })

hl.config({
    dwindle = { preserve_split = true, smart_split = false },   -- dwindle splits along the longer side, like autotiling
    misc = {
        disable_hyprland_logo = true,
        force_default_wallpaper = 0,
        background_color = col("mantle"),
        focus_on_activate = true,
        key_press_enables_dpms = true,
    },
    binds = { workspace_back_and_forth = true },
    input = {
        kb_layout = "us",
        repeat_delay = 250,        -- ms held before a key starts repeating (default 600)
        repeat_rate = 30,          -- repeats per second once it does (default 25)
        follow_mouse = 2,          -- like i3's focus_follows_mouse no: click to focus
    },
    cursor = { inactive_timeout = 5, hide_on_key_press = true },
})

-- ── Tab groups (Super+w): Catppuccin tabs instead of the default yellow ──
hl.config({
    group = {
        col = {
            border_active          = { colors = { col("mauve"), col("pink") }, angle = 45 },
            border_inactive        = col("surface0", "cc"),
            border_locked_active   = col("peach"),
            border_locked_inactive = col("surface0", "cc"),
        },
        groupbar = {
            font_family = "Agave Nerd Font",
            font_size = 14,
            font_weight_active = "bold",
            height = 26,
            gradients = true,
            gradient_rounding = 8,
            indicator_height = 0,
            gaps_in = 4,
            gaps_out = 4,
            text_color = col("crust"),
            text_color_inactive = col("text"),
            col = {
                active          = col("mauve"),
                inactive        = col("surface0", "dd"),
                locked_active   = col("peach"),
                locked_inactive = col("surface0", "dd"),
            },
        },
    },
})

-- ── Workspaces → monitors (same as i3) ────────────────────────────
for i = 1, 10 do
    local out = (i <= 4 and "DP-1") or (i <= 7 and "HDMI-A-1") or "DP-2"
    hl.workspace_rule({ workspace = tostring(i), monitor = out, persistent = true,
                        default = (i == 1 or i == 5 or i == 8) })
end

-- ── Workspace keys ────────────────────────────────────────────────
for i = 1, 10 do
    local key = i % 10
    hl.bind(mod .. " + " .. key,         hl.dsp.focus({ workspace = i }))
    hl.bind(mod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i, follow = false }))
end
hl.bind(mod .. " + comma",          hl.dsp.focus({ monitor = "l" }))
hl.bind(mod .. " + period",         hl.dsp.focus({ monitor = "r" }))
hl.bind(mod .. " + SHIFT + comma",  hl.dsp.window.move({ monitor = "l", follow = true }))
hl.bind(mod .. " + SHIFT + period", hl.dsp.window.move({ monitor = "r", follow = true }))
hl.bind(mod .. " + CTRL + comma",   hl.dsp.workspace.move({ monitor = "l" }))
hl.bind(mod .. " + CTRL + period",  hl.dsp.workspace.move({ monitor = "r" }))

-- ── Windows ───────────────────────────────────────────────────────
local dirs = { h = "left", j = "down", k = "up", l = "right",
               left = "left", down = "down", up = "up", right = "right" }
for key, d in pairs(dirs) do
    hl.bind(mod .. " + " .. key,         hl.dsp.focus({ direction = d }))
    hl.bind(mod .. " + SHIFT + " .. key, hl.dsp.window.move({ direction = d }))
end

hl.bind(mod .. " + F",             hl.dsp.window.fullscreen({ action = "toggle", mode = "fullscreen" }))
hl.bind(mod .. " + M",             hl.dsp.window.fullscreen({ action = "toggle", mode = "maximized" }))
hl.bind(mod .. " + SHIFT + Q",     hl.dsp.window.close())
hl.bind(mod .. " + SHIFT + space", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + ALT + space",   hl.dsp.window.cycle_next({ floating = true }))
hl.bind(mod .. " + E",             hl.dsp.layout("togglesplit"))
hl.bind(mod .. " + P",             hl.dsp.window.pin({ action = "toggle" }))
-- tabs: Super+w turns the window into a tab group, Super+[ / ] switch tabs
hl.bind(mod .. " + W",             hl.dsp.group.toggle())
hl.bind(mod .. " + bracketleft",   hl.dsp.group.prev())
hl.bind(mod .. " + bracketright",  hl.dsp.group.next())

hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- resize mode: hjkl (Shift = bigger), Esc/Enter to leave
hl.bind(mod .. " + R", hl.dsp.submap("resize"))
hl.define_submap("resize", function()
    local steps = { h = { -20, 0 }, l = { 20, 0 }, k = { 0, -20 }, j = { 0, 20 } }
    for key, s in pairs(steps) do
        hl.bind(key,              hl.dsp.window.resize({ x = s[1],     y = s[2],     relative = true }), { repeating = true })
        hl.bind("SHIFT + " .. key, hl.dsp.window.resize({ x = s[1] * 4, y = s[2] * 4, relative = true }), { repeating = true })
    end
    hl.bind("Escape",       hl.dsp.submap("reset"))
    hl.bind("Return",       hl.dsp.submap("reset"))
    hl.bind(mod .. " + R",  hl.dsp.submap("reset"))
end)

-- ── Scratchpads (special workspaces) ──────────────────────────────
hl.bind(mod .. " + grave",         hl.dsp.exec_cmd("~/.local/bin/dropdown-term"))
hl.bind(mod .. " + minus",         hl.dsp.workspace.toggle_special("scratch"))
hl.bind(mod .. " + SHIFT + minus", hl.dsp.window.move({ workspace = "special:scratch" }))

-- ── Launchers ─────────────────────────────────────────────────────
hl.bind(mod .. " + Return", hl.dsp.exec_cmd(terminal))
-- kitty attached to tmux session "main" (shared with the iPad over mosh; started at boot by tmux.service)
hl.bind(mod .. " + SHIFT + Return", hl.dsp.exec_cmd(terminal .. " -e tmux new -A -s main"))
hl.bind(mod .. " + D",      hl.dsp.exec_cmd("rofi -show drun"))
hl.bind(mod .. " + space",  hl.dsp.exec_cmd("rofi -show drun"))   -- same app launcher, Spotlight-style key
hl.bind(mod .. " + Tab",    hl.dsp.exec_cmd("rofi -show window"))
hl.bind(mod .. " + V",      hl.dsp.exec_cmd(scripts .. "/clipboard.sh"))
hl.bind(mod .. " + C",      hl.dsp.exec_cmd("rofi -show calc -modi calc -no-show-match -no-sort"))
hl.bind(mod .. " + Escape", hl.dsp.exec_cmd("~/.config/rofi/powermenu.sh"))
hl.bind(mod .. " + SHIFT + E", hl.dsp.exec_cmd("~/.config/rofi/powermenu.sh"))
hl.bind(mod .. " + X",      hl.dsp.exec_cmd("loginctl lock-session"))
hl.bind(mod .. " + N",      hl.dsp.exec_cmd("~/.config/eww/scripts/toggle.sh"))

hl.bind(mod .. " + SHIFT + B", hl.dsp.exec_cmd("brave"))
hl.bind(mod .. " + SHIFT + D", hl.dsp.exec_cmd("sh -c 'command -v vesktop >/dev/null && exec vesktop || exec discord'"))
hl.bind(mod .. " + SHIFT + O", hl.dsp.exec_cmd("obsidian"))
hl.bind(mod .. " + SHIFT + Y", hl.dsp.exec_cmd("code"))
hl.bind(mod .. " + SHIFT + S", hl.dsp.exec_cmd(scripts .. "/screenshot.sh"))
hl.bind("Print",               hl.dsp.exec_cmd(scripts .. "/screenshot.sh"))
hl.bind(mod .. " + SHIFT + F", hl.dsp.exec_cmd("kitty --class yazi -e yazi"))
hl.bind(mod .. " + SHIFT + G", hl.dsp.exec_cmd("kitty --class lazygit -e lazygit"))
hl.bind(mod .. " + SHIFT + M", hl.dsp.exec_cmd("hyprctl clients | grep -q 'class: btop-mon' || kitty --class btop-mon -o font_size=11 btop"))
hl.bind(mod .. " + SHIFT + W", hl.dsp.exec_cmd("~/.local/bin/wall"))
hl.bind(mod .. " + SHIFT + A", hl.dsp.exec_cmd("~/.local/bin/audio-menu"))
hl.bind(mod .. " + O",         hl.dsp.exec_cmd(scripts .. "/overview.py"))
hl.bind(mod .. " + Z",         hl.dsp.exec_cmd(scripts .. "/wallview.sh"))   -- wallpaper view: hide all windows + bars (again = back)
hl.bind(mod .. " + SHIFT + V", hl.dsp.exec_cmd(scripts .. "/visualizer.sh toggle"))

-- ── Media / volume ────────────────────────────────────────────────
local L, LR = { locked = true }, { locked = true, repeating = true }
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("~/.local/bin/vol up"),   LR)
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("~/.local/bin/vol down"), LR)
hl.bind("XF86AudioMute",        hl.dsp.exec_cmd("~/.local/bin/vol mute"), L)
hl.bind("XF86AudioMicMute",     hl.dsp.exec_cmd("pactl set-source-mute @DEFAULT_SOURCE@ toggle"), L)
hl.bind("XF86AudioPlay",        hl.dsp.exec_cmd("playerctl play-pause"), L)
hl.bind("XF86AudioNext",        hl.dsp.exec_cmd("playerctl next"),       L)
hl.bind("XF86AudioPrev",        hl.dsp.exec_cmd("playerctl previous"),   L)
hl.bind(mod .. " + F10", hl.dsp.exec_cmd("~/.local/bin/vol mute"), L)
hl.bind(mod .. " + F11", hl.dsp.exec_cmd("~/.local/bin/vol down"), LR)
hl.bind(mod .. " + F12", hl.dsp.exec_cmd("~/.local/bin/vol up"),   LR)
hl.bind(mod .. " + SHIFT + P", hl.dsp.exec_cmd("playerctl play-pause"), L)
hl.bind(mod .. " + SHIFT + bracketright", hl.dsp.exec_cmd("playerctl next"), L)
hl.bind(mod .. " + SHIFT + bracketleft",  hl.dsp.exec_cmd("playerctl previous"), L)
hl.bind(mod .. " + SHIFT + N", hl.dsp.exec_cmd(scripts .. "/music.sh"))
hl.bind(mod .. " + B", hl.dsp.exec_cmd(scripts .. "/dock.sh toggle"))
hl.bind(mod .. " + T", hl.dsp.exec_cmd("~/.local/bin/layouts"))
hl.bind(mod .. " + U", hl.dsp.exec_cmd("~/.local/bin/habit"))                          -- tick off habits
hl.bind(mod .. " + SHIFT + U", hl.dsp.exec_cmd("~/.config/eww/scripts/toggle.sh habits"))   -- habit heatmaps
hl.bind(mod .. " + SHIFT + T", hl.dsp.exec_cmd("~/.local/bin/rice"))   -- theme picker
hl.bind(mod .. " + A", hl.dsp.exec_cmd("swaync-client -t -sw"))
hl.bind(mod .. " + CTRL + A", hl.dsp.exec_cmd("swaync-client -C -sw"))   -- clear all

-- ── Session ───────────────────────────────────────────────────────
hl.bind(mod .. " + SHIFT + C", hl.dsp.reload_config())

-- ── Window rules ──────────────────────────────────────────────────
hl.window_rule({ name = "no-maximize", match = { class = ".*" }, suppress_event = "maximize" })
hl.window_rule({ name = "xwayland-drags",
    match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false },
    no_focus = true })

hl.window_rule({ name = "discord",  match = { class = "^(discord|vesktop)$" }, workspace = "5 silent" })
hl.window_rule({ name = "spotify",  match = { class = "^(spotify|Spotify)$" },        workspace = "6 silent" })
-- Spotify asks for focus on every click; honouring that warped the cursor to the window centre
hl.window_rule({ name = "spotify-nowarp", match = { class = "^(spotify|Spotify)$" }, focus_on_activate = false })
hl.window_rule({ name = "music-tui", match = { class = "^spotify-tui$" },
    workspace = "special:music silent", float = true, size = "1500 900", center = true })
hl.window_rule({ name = "btop",     match = { class = "^btop-mon$" },          workspace = "8 silent" })
hl.window_rule({ name = "dropdown", match = { class = "^dropdown$" },
    workspace = "special:dropdown silent", float = true, size = "1800 800", center = true })
hl.window_rule({ name = "floaters",
    match = { class = "^(pavucontrol|org.pulseaudio.pavucontrol|nm-connection-editor|swappy|hyprpolkitagent)$" },
    float = true, center = true })
hl.window_rule({ name = "bluetui", match = { class = "^bluetui$" }, float = true, size = "900 600", center = true })
hl.window_rule({ name = "mixer-size", match = { class = "^(pavucontrol|org.pulseaudio.pavucontrol)$" }, size = "1000 650" })
hl.window_rule({ name = "pip", match = { title = "^Picture.in.[Pp]icture$" }, float = true, pin = true })
hl.window_rule({ name = "terminal-alpha", match = { class = "^(kitty|dropdown|btop-mon|yazi|lazygit)$" }, opacity = "0.97" })

-- ── Layer rules: blur behind bar, launcher, notifications, dashboard ─
-- (waybar names its layers after each bar: "main", "side")
-- swaync: frosted sidebar sliding in from the right, popups slide in too
hl.layer_rule({ name = "swaync-cc", match = { namespace = "^swaync-control-center$" }, blur = true, ignore_alpha = 0.3, animation = "slide right" })
hl.layer_rule({ name = "swaync-popups", match = { namespace = "^swaync-notification-window$" }, blur = true, ignore_alpha = 0.3, animation = "slide right" })
-- eww dashboard (Super+n / click the clock): drops down from the bar
hl.layer_rule({ name = "eww-dash", match = { namespace = "^eww-dashboard$" }, blur = true, ignore_alpha = 0.2, animation = "slide top" })
-- rofi menus: dim everything behind them and pop in
hl.layer_rule({ name = "rofi-focus", match = { namespace = "^rofi$" }, dim_around = true, animation = "popin 90%" })
for _, ns in ipairs({ "main", "side", "rofi", "notifications", "gtk-layer-shell", "nwg-dock" }) do
    hl.layer_rule({ name = "blur-" .. ns, match = { namespace = "^" .. ns .. "$" }, blur = true, ignore_alpha = 0.2 })
end

-- ── Overview snapshots: refresh a workspace's thumbnail whenever it's shown ─
hl.on("workspace.active", function()
    hl.exec_cmd(scripts .. "/ws-snap.sh")
end)
