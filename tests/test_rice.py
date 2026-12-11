"""Theme switcher (scripts/.local/bin/rice): palettes, colour swapping, and rendering every theme
into a fresh $HOME the way a new machine would after cloning + stowing."""
import json, re, tomllib

import pytest

from conftest import REPO, load_script

THEMES = sorted(p.parent.name for p in (REPO / "rice/.config/rice/themes").glob("*/theme.toml"))
HEX = re.compile(r"^[0-9a-f]{6}$")


@pytest.fixture
def rice(fresh_home, monkeypatch):
    r = load_script(REPO / "scripts/.local/bin/rice", "rice")
    monkeypatch.setattr(r, "avatar", lambda theme: None)       # needs the wallpaper images (machine test)
    monkeypatch.setattr(r, "GTK_SRC", str(fresh_home / "no-gtk-theme"))
    return r


def test_there_are_themes():
    assert "gojo" in THEMES and len(THEMES) >= 2


@pytest.mark.parametrize("name", THEMES)
def test_theme_file_is_valid(name):
    d = REPO / "rice/.config/rice/themes" / name
    t = tomllib.loads((d / "theme.toml").read_text())
    for k, v in t.get("colors", {}).items():
        assert HEX.match(v.lstrip("#").lower()), f"{name}: colors.{k} = {v!r}"
    if t.get("colors"):
        assert {"bg", "fg"} <= set(t["colors"]), f"{name}: needs bg and fg"
    w = t["wallpaper"]
    if w.get("mode", "span") in ("span", "fill"):
        assert "image" in w
    else:
        assert "default" in w and "image" in w["default"]
    assert (d / "preview.jpg").exists(), f"{name}: no preview card for the picker (rice preview {name})"


def test_palette_endpoints_and_roles(rice):
    p = rice.palette({"colors": {"bg": "#101010", "fg": "#f0f0f0", "accent": "#ff0000", "teal": "#00ffee"}})
    assert set(p) == set(rice.MACCHIATO)
    assert all(HEX.match(v) for v in p.values())
    assert (p["base"], p["text"], p["mauve"], p["teal"]) == ("101010", "f0f0f0", "ff0000", "00ffee")
    lums = [rice.lum(p[n]) for n in rice.NEUTRALS]
    assert lums == sorted(lums)                                  # neutrals ramp dark -> light
    assert rice.palette({}) == rice.MACCHIATO                   # no colours = stock Macchiato


def test_remap_handles_every_colour_syntax(rice):
    pal = dict(rice.MACCHIATO, mauve="112233")
    src = "a #C6A0F6; b rgba(c6a0f6ff); c ##c6a0f6; d rgba(198, 160, 246, 0.5); e 198,160,246; f #c6a0f6aa"
    out = rice.remap(src, pal)
    assert "c6a0f6" not in out.lower() and "198" not in out
    assert out == "a #112233; b rgba(112233ff); c ##112233; d rgba(17, 34, 51, 0.5); e 17,34,51; f #112233aa"


def test_tokens_fill_defaults_and_overrides(rice):
    t = rice.tokens({"text": {"lock_left": "AB"}})
    assert t["LOCK_LEFT"] == "A\\nB" and t["CC_LABEL"] == rice.DEFAULT_TEXT["cc_label"]


def test_every_source_file_exists_in_the_repo(fresh_home, rice):
    missing = [src for src, _ in rice.TARGETS if not (fresh_home / ".config" / src).exists()]
    assert not missing, f"rice TARGETS whose source isn't in the repo: {missing}"


@pytest.mark.parametrize("name", THEMES)
def test_render_into_fresh_home(fresh_home, rice, name):
    theme = rice.load(name)
    rice.render(theme)
    pal = rice.palette(theme)
    cfg = fresh_home / ".config"
    for src, dst in rice.TARGETS:
        out = (cfg / dst).read_text()
        assert "@@" not in out, f"{dst}: unfilled token"
        for n, v in rice.MACCHIATO.items():                      # every swapped colour is gone
            if pal[n] != v and n != "shadow":
                assert not re.search(rf"(?i)(?<=[#(]){v}", out), f"{name}: {dst} still has {n} #{v}"
    json.loads((cfg / "swaync/config.json").read_text())
    for f in ("spotify-player/theme.toml", "starship.toml", "yazi/flavors/rice.yazi/flavor.toml"):
        tomllib.loads((cfg / f).read_text())
    tmux = (cfg / "tmux/rice.conf").read_text()
    assert len(re.findall(r'^set -g @thm_\w+ "#[0-9a-f]{6}"$', tmux, re.M)) == len(rice.TMUX)
    lua = (cfg / "hypr/rice-colors.lua").read_text()
    assert len(re.findall(r'^    \w+ = "[0-9a-f]{6}",$', lua, re.M)) == len(rice.MACCHIATO)
    assert f"#{pal['mauve']}" in (fresh_home / ".local/share/nwg-dock-hyprland/images/task-single.svg").read_text()
    nvim = (fresh_home / ".local/state/rice/nvim.lua").read_text()
    assert nvim.startswith("-- generated") and "header" in nvim


def test_shadow_title_covers_theme_titles(rice):
    for name in THEMES:
        title = rice.load(name).get("text", {}).get("nvim_title", "GOJO")
        assert set(title.upper()) <= set(rice.SHADOW), f"{name}: no figlet letters for {title}"


def test_crop_output_size(rice, tmp_path):
    from PIL import Image
    src = tmp_path / "in.png"
    Image.new("RGB", (800, 300), "red").save(src)
    im = rice.crop(str(src), (200, 400), zoom=2, mirror=True, blur=1, dim=0.5)
    assert im.size == (200, 400) and im.getpixel((100, 200))[0] < 200     # dimmed red


# ── switching themes for real (every desktop command is a fake) ──────────────────────────────────

MONITORS = [dict(name="HDMI-A-1", width=1920, height=1080, transform=1, scale=1.0),
            dict(name="DP-1", width=3440, height=1440, transform=0, scale=1.0),
            dict(name="DP-2", width=1920, height=1080, transform=0, scale=1.0)]
DESKTOP = ["hyprctl", "pkill", "swaync-client", "eww", "gsettings", "tmux", "nvim", "notify-send",
           "swaybg", "sleep"]


def wall_mode(name):
    return rice_theme(name)["wallpaper"].get("mode", "span")


def rice_theme(name):
    return tomllib.loads((REPO / "rice/.config/rice/themes" / name / "theme.toml").read_text())


@pytest.fixture
def desktop(rice, fresh_home, tmp_path, monkeypatch):
    """A desktop where every command rice runs is a fake that logs its argv to `log`.

    PATH holds only the fakes. Like a Hyprland keybind (the Super+Shift+T picker), it does NOT
    include ~/.local/bin: rice must find its own helpers (`wall`) without it. That was the bug where
    switching to gojo kept megumi's wallpaper."""
    log = tmp_path / "log"
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (tmp_path / "monitors.json").write_text(json.dumps(MONITORS))

    def fake(path, extra=""):
        path.write_text(f'#!/bin/bash\necho "${{0##*/}} $*" >> "{log}"\n{extra}\n')
        path.chmod(0o755)

    for name in DESKTOP:
        fake(bindir / name, f'[ "$1 $2" = "monitors -j" ] && printf "%s" "$(<{tmp_path}/monitors.json)"'
                            if name == "hyprctl" else "")
    fake(fresh_home / ".local/bin/wall")                      # the real one is covered in test_scripts
    monkeypatch.setenv("PATH", str(bindir))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path / "run"))
    monkeypatch.setattr(rice, "SDDM", str(tmp_path / "no-sddm"))   # never touch the real login theme
    monkeypatch.setattr(rice, "sh", lambda cmd: None)              # the dock restart (detached)

    class Img:                                                # per-monitor crops: images are a machine test
        def save(self, f):
            open(f, "w").write("png")
    monkeypatch.setattr(rice, "crop", lambda *a, **k: Img())

    def calls(cmd):
        lines = log.read_text().splitlines() if log.exists() else []
        if cmd is None:                                       # everything, in order
            return [l.split() for l in lines]
        return [l.split()[1:] for l in lines if l.split()[0] == cmd]
    return calls


@pytest.mark.parametrize("name", THEMES)
def test_apply_sets_the_themes_wallpaper(desktop, rice, fresh_home, name):
    rice.apply(name, quiet=True)
    assert (fresh_home / ".local/state/rice/current").read_text() == name
    w = rice_theme(name)["wallpaper"]
    if wall_mode(name) in ("span", "fill"):
        flag = "-s" if wall_mode(name) == "span" else "-f"
        assert desktop("wall") == [[flag, str(fresh_home / w["image"].removeprefix("~/"))]]
    else:
        assert sorted(c[1] for c in desktop("swaybg")) == sorted(m["name"] for m in MONITORS)
    assert not [c for c in desktop("notify-send") if "critical" in c], "apply reported a failure"
    assert ["-SIGUSR2", "-x", "waybar"] in desktop("pkill")    # and the rest of the desktop reloaded


@pytest.mark.parametrize("first,second", [("megumi", "gojo"), ("gojo", "megumi")])
def test_switching_ends_on_the_new_themes_wallpaper(desktop, rice, fresh_home, first, second):
    """The reported case: megumi (per-monitor, swaybg) -> gojo (span, via `wall`), and back."""
    rice.apply(first, quiet=True)
    rice.apply(second, quiet=True)
    last = [c for c in desktop(None) if c[0] in ("wall", "swaybg")][-1]
    if wall_mode(second) == "per-monitor":
        assert last[0] == "swaybg"
        assert open(rice.WALLCACHE + "/current").read() == "rice\nrice\n"   # login restore -> rice
    else:
        assert last == ["wall", "-s", str(fresh_home / rice_theme(second)["wallpaper"]["image"][2:])]


def test_apply_finishes_and_reports_when_the_wallpaper_fails(desktop, rice, fresh_home):
    (fresh_home / ".local/bin/wall").write_text("#!/bin/bash\nexit 1\n")
    rice.apply("gojo", quiet=True)
    assert ["-SIGUSR2", "-x", "waybar"] in desktop("pkill")    # colours still reloaded
    assert any("critical" in c for c in desktop("notify-send"))
