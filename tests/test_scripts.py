"""Shell scripts run against fake hyprctl/eww/kitten commands, so nothing on the real desktop changes."""
import json, os, re, shutil, signal, subprocess, time

import pytest

from conftest import REPO

TOGGLE = REPO / "eww/.config/eww/scripts/toggle.sh"
VIZ = REPO / "hypr/.config/hypr/scripts/visualizer.sh"

DESK = [  # this desk: two portrait screens around an ultrawide; ids deliberately not in screen order
    {"id": 1, "name": "HDMI-A-1", "model": "LS22D40xG", "width": 1920, "height": 1080, "transform": 1, "focused": False},
    {"id": 0, "name": "DP-1", "model": "Sceptre O34", "width": 3440, "height": 1440, "transform": 0, "focused": False},
    {"id": 2, "name": "DP-2", "model": "LF22T450F", "width": 1920, "height": 1080, "transform": 1, "focused": False},
]


@pytest.fixture
def desk(tmp_path, fake_bin, monkeypatch):
    """fake hyprctl serving monitors.json; fake eww logging each call (args separated by |)"""
    mons = tmp_path / "monitors.json"
    log = tmp_path / "eww.log"
    fake_bin("hyprctl", f'[ "$1" = monitors ] && cat "{mons}"')
    fake_bin("eww", f'''[ "$1" = active-windows ] && {{ cat "{tmp_path}/active" 2>/dev/null; exit; }}
(IFS='|'; echo "$*") >> "{log}"''')
    monkeypatch.setenv("HYPRLAND_INSTANCE_SIGNATURE", "test")
    monkeypatch.setenv("HOME", str(tmp_path))

    def set_monitors(focused, ms=DESK):
        mons.write_text(json.dumps([dict(m, focused=m["name"] == focused) for m in ms]))
    return set_monitors, log, tmp_path


def opened_on(log):
    calls = [l.split("|") for l in log.read_text().splitlines()]
    return [c[c.index("--screen") + 1] for c in calls if c[:2] == ["open", "dashboard"]]


@pytest.mark.parametrize("focused", ["HDMI-A-1", "DP-1", "DP-2"])
def test_dashboard_always_opens_on_the_ultrawide(desk, focused):
    set_monitors, log, _ = desk
    set_monitors(focused)
    subprocess.run([str(TOGGLE)], check=True, timeout=20)
    assert opened_on(log) == ["Sceptre O34"]          # by model: eww's screen numbers != Hyprland ids


def test_dashboard_on_a_landscape_laptop(desk):
    set_monitors, log, _ = desk
    set_monitors("eDP-1", [{"id": 0, "name": "eDP-1", "model": "0x08DF", "width": 1920, "height": 1200,
                            "transform": 0, "focused": True}])
    subprocess.run([str(TOGGLE)], check=True, timeout=20)
    assert opened_on(log) == ["0x08DF"]


def test_dashboard_closes_when_open(desk):
    set_monitors, log, tmp = desk
    set_monitors("DP-1")
    (tmp / "active").write_text("dashboard: dashboard\n")
    subprocess.run([str(TOGGLE)], check=True, timeout=20)
    assert log.read_text().splitlines() == ["close|dashboard"]


# ---- wallpaper visualizer -------------------------------------------------------------------

def wait_for(cond, timeout=8):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.1)
    return False


@pytest.fixture
def viz(tmp_path, fake_bin, monkeypatch):
    """visualizer.sh with a fake kitten whose 'cava' is a sleep renamed to match the real pattern"""
    conf = tmp_path / "viz-test.conf"
    mons = tmp_path / "monitors"
    mons.write_text('[{"name": "DP-1"}]')
    fake_bin("hyprctl", f'cat "{mons}"')
    # kitten panel ... cava -p CONF  ->  process whose command line starts "cava -p CONF"
    # (a renamed bash, not sleep: Nix's coreutils is one binary that picks its tool by name)
    fake_bin("kitten", 'while [ "$1" != cava ]; do shift; done\n'
                       'exec -a "cava -p $3" bash -c "while :; do sleep 0.2; done"')
    run = tmp_path / "run"
    run.mkdir()
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(run))
    monkeypatch.setenv("VIZ_CONF", str(conf))
    monkeypatch.setenv("VIZ_POLL", "0.2")
    pattern = f"^cava -p {conf}"

    def count():
        r = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
        return len(r.stdout.split())

    def start(*args):
        return subprocess.Popen([str(VIZ), *args], start_new_session=True,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs = []
    yield start, count, pattern, mons, procs
    for p in procs:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    subprocess.run(["pkill", "-f", pattern])


def test_visualizer_single_instance_restart_and_toggle(viz):
    start, count, pattern, mons, procs = viz
    loop = start()
    procs.append(loop)
    assert wait_for(lambda: count() == 1), "panel didn't start"
    second = start()                                   # login autostart + hyprctl reload both call it
    assert second.wait(5) == 0 and count() == 1
    subprocess.run(["pkill", "-f", pattern])           # what `rice` does after a theme switch
    assert wait_for(lambda: count() == 1), "panel wasn't redrawn after cava died"
    assert start("toggle").wait(5) == 0                # toggle off
    assert loop.wait(5) == 0 and count() == 0
    procs.append(start("toggle"))                      # toggle on again
    assert wait_for(lambda: count() == 1)


def test_visualizer_waits_for_its_monitor(viz):
    start, count, pattern, mons, procs = viz
    mons.write_text("[]")                              # DP-1 asleep / unplugged
    procs.append(start())
    time.sleep(1)
    assert count() == 0
    mons.write_text('[{"name": "DP-1"}]')
    assert wait_for(lambda: count() == 1), "panel didn't come back with the monitor"


# ---- installer ------------------------------------------------------------------------------

def test_install_into_empty_home(tmp_path):
    """links every package, moves a conflicting file aside, and generates the themed files.
    Runs from a copy of the repo: stow links whole folders, so `rice render` writes through them
    into whichever repo the links point at (and this machine's live desktop reads this one)."""
    repo = tmp_path / "repo"
    files = subprocess.run(["git", "-C", str(REPO), "ls-files", "-co", "--exclude-standard"],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    for f in files:
        if (REPO / f).is_file():
            (repo / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / f, repo / f)
    live = [REPO / "waybar/.config/waybar/style.css", REPO / "kitty/.config/kitty/rice.conf", REPO / "gtk/.config/gtk-4.0"]
    live_files = lambda: [(p, p.stat().st_mtime_ns if p.is_file() else sorted(os.listdir(p)))
                          for p in live if p.exists()]
    before = live_files()
    home = tmp_path / "home"
    home.mkdir()
    (home / ".zshrc").write_text("# distro default\n")
    env = dict(os.environ, SKIP_PACKAGES="1", SKIP_SUDO="1", SKIP_NET="1", TARGET=str(home))
    r = subprocess.run([str(repo / "install.sh")], env=env, capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    assert (home / ".zshrc").resolve() == (repo / "zsh/.zshrc").resolve()
    backups = list(home.glob("dotfiles-backup-*/.zshrc"))
    assert len(backups) == 1 and backups[0].read_text() == "# distro default\n"
    assert (home / ".config/hypr/hyprland.lua").exists()
    assert (home / ".local/bin/rice").exists()
    assert (home / ".config/tmux/rice.conf").exists()          # rice render ran
    assert live_files() == before, "the installer wrote into the real repo"
    # rerunning is harmless
    r = subprocess.run([str(repo / "install.sh")], env=env, capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]


# ---- layouts (Super+t) --------------------------------------------------------------------

@pytest.fixture
def layouts_env(tmp_path, fake_bin, monkeypatch):
    home = tmp_path / "home"
    (home / ".config/hypr").mkdir(parents=True)
    (home / ".config/hypr/layouts.json").write_text(json.dumps({"layouts": {"work": {
        "label": "work", "apps": [{"class": "^brave", "cmd": "brave", "workspace": 1}]}}}))
    clients = tmp_path / "clients.json"
    log = tmp_path / "dispatch.log"
    fake_bin("hyprctl", f'''case "$1" in
  clients) cat "{clients}" ;;
  activeworkspace) echo '{{"id": 1}}' ;;
  dispatch) echo "$2" >> "{log}" ;;
esac''')
    fake_bin("notify-send", "true")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("HYPRLAND_INSTANCE_SIGNATURE", "session-2")

    def run(*windows, state=None):
        clients.write_text(json.dumps([{"address": a, "class": "brave-browser", "title": "",
                                        "workspace": {"id": 1}} for a in windows]))
        if state is not None:
            (home / ".cache/layouts").mkdir(parents=True, exist_ok=True)
            (home / ".cache/layouts/work.json").write_text(json.dumps(state))
        log.write_text("")
        subprocess.run([str(REPO / "scripts/.local/bin/layouts"), "work"], check=True, timeout=30)
        return log.read_text()
    return run


def test_layout_off_closes_only_the_windows_it_opened(layouts_env):
    out = layouts_env("0xA", "0xB", state={"session": "session-2", "launched": [{"class": "^brave"}],
                                            "addresses": ["0xA"]})
    assert "address:0xA" in out and "address:0xB" not in out       # 0xB: a Brave window you opened


def test_layout_state_from_an_earlier_login_counts_as_off(layouts_env):
    out = layouts_env("0xB", state={"session": "session-1", "launched": [{"class": "^brave"}],
                                     "addresses": ["0xB"]})
    assert "window.close" not in out and "window.move" in out          # turned on, nothing closed


# ---- audio menu (Super+Shift+a) and weather ------------------------------------------------

def test_audio_menu_lists_bluetooth_speaker(tmp_path, fake_bin):
    cards = [
        {"name": "alsa_card.pci-0000_26_00.1", "active_profile": "output:hdmi-stereo",
         "properties": {"device.description": "TU104 HDMI"},
         "profiles": {"off": {"description": "Off"},
                      "output:hdmi-stereo": {"description": "Digital Stereo (HDMI) Output"}}},
        {"name": "bluez_card.88_C6_26_00_00_00", "active_profile": "a2dp-sink-sbc",
         "properties": {"device.description": "Test Speaker"},
         "profiles": {"off": {"description": "Off"}, "a2dp-sink": {"description": "High Fidelity Playback (A2DP Sink)"},
                      "a2dp-sink-sbc": {"description": "High Fidelity Playback (A2DP Sink, codec SBC)"},
                      "headset-head-unit": {"description": "Headset Head Unit (HSP/HFP)"}}},
    ]
    sinks = [{"name": "bluez_output.88_C6", "description": "Test Speaker",
              "properties": {"device.name": "bluez_card.88_C6_26_00_00_00"}}]
    (tmp_path / "cards.json").write_text(json.dumps(cards))
    (tmp_path / "sinks.json").write_text(json.dumps(sinks))
    fake_bin("pactl", f'''case "$*" in
  "-f json list cards") cat "{tmp_path}/cards.json" ;;
  "-f json list sinks") cat "{tmp_path}/sinks.json" ;;
  get-default-sink) echo bluez_output.88_C6 ;;
esac''')
    fake_bin("pamixer", 'case "$1" in --get-volume) echo 40 ;; --get-mute) echo false ;; esac')
    fake_bin("rofi", f'cat > "{tmp_path}/rows"; exit 1')
    subprocess.run([str(REPO / "scripts/.local/bin/audio-menu")], check=True, timeout=20)
    rows = (tmp_path / "rows").read_text().splitlines()
    bt = [r for r in rows if "Bluetooth" in r]
    assert len(bt) == 1 and "Test Speaker" in bt[0]                # one row, no call-quality profile
    assert "\U000F0765" in bt[0]                                   # marked as where sound goes now
    assert any("HDMI" in r for r in rows)


def test_weather_without_location_says_so(tmp_path):
    r = subprocess.run([str(REPO / "waybar/.config/waybar/scripts/weather.py")], capture_output=True, text=True,
                       env=dict(os.environ, WEATHER_LOCATION=str(tmp_path / "none")), timeout=20)
    out = json.loads(r.stdout)
    assert out["class"] == "error" and "no location" in out["tooltip"]


def test_wall_restore_hands_over_to_rice_without_local_bin_on_path(fresh_home, tmp_path):
    """At login Hyprland runs `wall --restore` with no ~/.local/bin on PATH. For a per-monitor rice
    theme it must still reach `rice wallpaper` (it used to call `rice` by bare name)."""
    log = tmp_path / "log"
    rice = fresh_home / ".local/bin/rice"
    rice.write_text(f'#!/bin/bash\necho "rice $*" >> "{log}"\n')
    (fresh_home / ".cache/wall").mkdir(parents=True)
    (fresh_home / ".cache/wall/current").write_text("rice\nrice\n")
    sysdir = os.path.dirname(shutil.which("mkdir"))           # wall needs mkdir, nothing of ours
    assert not os.path.exists(os.path.join(sysdir, "rice"))
    env = {"HOME": str(fresh_home), "PATH": sysdir}
    r = subprocess.run([shutil.which("bash"), str(fresh_home / ".local/bin/wall"), "--restore"], env=env,
                       capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, r.stderr
    assert log.read_text() == "rice wallpaper\n"


# ── other screen setups (a laptop): the desk's main screen is DP-1, a laptop's is usually eDP-1 ──────

LAPTOP = [{"id": 0, "name": "eDP-1", "model": "0x0BCA", "width": 2560, "height": 1600, "transform": 0, "focused": True}]
LOCK = REPO / "hypr/.config/hypr/scripts/lock.sh"
DOCK = REPO / "hypr/.config/hypr/scripts/dock.sh"


@pytest.fixture
def lock_env(desk, fake_bin, monkeypatch):
    """lock.sh against a fake hyprlock that records its arguments and the config it was given."""
    set_monitors, _, tmp = desk
    fake_bin("pidof", "exit 1")                                       # no hyprlock running yet
    fake_bin("hyprlock", f'''echo "$*" > "{tmp}/args"
[ "$1" = -c ] && cp "$2" "{tmp}/used.conf" || true''')
    monkeypatch.setenv("LOCK_CONF", str(REPO / "hypr/.config/hypr/hyprlock.src.conf"))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp))

    def run(monitors, focused):
        set_monitors(focused, monitors)
        r = subprocess.run([str(LOCK)], capture_output=True, text=True, timeout=10)
        assert r.returncode == 0, r.stderr
        return (tmp / "args").read_text().strip(), tmp / "used.conf"
    return run


def test_lock_on_the_desk_uses_the_config_as_is(lock_env):
    args, _ = lock_env(DESK, "DP-1")
    assert args == ""


def test_lock_on_a_laptop_puts_the_password_field_on_its_screen(lock_env):
    args, used = lock_env(LAPTOP, "eDP-1")
    assert args.startswith("-c ")
    conf = used.read_text()
    src = (REPO / "hypr/.config/hypr/hyprlock.src.conf").read_text()
    assert "monitor = DP-1" not in conf
    assert "input-field" in conf and "~/.cache/wall/eDP-1.png" in conf
    # every block that was on DP-1 now has an empty monitor (= every screen)
    assert len(re.findall(r"(?m)^\s*monitor\s*=\s*$", conf)) == len(re.findall(r"(?m)^\s*monitor\s*=\s*DP-1\s*$", src))


def test_dock_goes_on_the_ultrawide_or_the_laptop_screen(desk, fake_bin):
    set_monitors, _, tmp = desk
    fake_bin("pgrep", "exit 1")                                       # dock not running
    fake_bin("nwg-dock-hyprland", f'echo "$*" > "{tmp}/dock"')
    for mons, focused, want in ((DESK, "HDMI-A-1", "DP-1"), (LAPTOP, "eDP-1", "eDP-1")):
        set_monitors(focused, mons)
        subprocess.run([str(DOCK)], check=True, timeout=10)
        args = (tmp / "dock").read_text().split()
        assert args[args.index("-o") + 1] == want


def test_a_waybar_bar_shows_on_unknown_screens():
    """Each bar is pinned to a desk output; the main one must also accept any other screen."""
    src = (REPO / "waybar/.config/waybar/config.src.jsonc").read_text()
    outputs = re.findall(r'"output":\s*(\[[^\]]*\]|"[^"]*")', src)
    lists = [json.loads(o) for o in outputs if o.startswith("[")]
    assert any(l[-1] == "*" and "!eDP-1" not in l for l in lists), outputs


PROGRESS = REPO / "waybar/.config/waybar/scripts/progress.py"


def test_progress_module_hidden_without_data_and_set_adds_a_project(tmp_path, fake_bin):
    fake_bin("pkill", "")                                       # don't signal the real waybar
    env = dict(os.environ, PROGRESS_FILE=str(tmp_path / "p.json"), PATH=f"{tmp_path / 'bin'}:{os.environ['PATH']}")
    run = lambda *a: subprocess.run([str(PROGRESS), *a], capture_output=True, text=True, env=env, timeout=20)
    assert json.loads(run().stdout)["text"] == ""               # no data: empty text, waybar hides it
    assert run("set", "demo", "42", "a <note> & more").returncode == 0
    run("set", "other", "150")
    out = json.loads(run().stdout)
    assert "other" in out["text"] and out["percentage"] == 100 and out["class"] == "done"   # last set first, clamped
    assert "&lt;note&gt; &amp; more" in out["tooltip"]          # pango markup escaped
    assert "demo" in out["tooltip"] and "42%" in out["tooltip"]
