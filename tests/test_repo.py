"""Static checks on the repo, plus `machine` checks that this computer matches it (packages
installed, stow links in place, wallpapers present). On a new machine, run after install.sh."""
import json, os, re, shutil, subprocess, tomllib
from pathlib import Path

import pytest

from conftest import REPO, stow_packages, tracked_files

NOT_PACKAGES = {"extras", "packages", "tests"}


def files_with_shebang(pattern):
    out = []
    for pkg in stow_packages():
        for f in tracked_files(pkg):
            p = REPO / f
            try:
                first = p.open("rb").readline()
            except OSError:
                continue
            if re.match(pattern, first):
                out.append(p)
    return out


BASH = files_with_shebang(rb"#!\s*/(usr/)?bin/(env )?bash")
PYTHON = files_with_shebang(rb"#!.*python")


def package_list(name):
    lines = (REPO / "packages" / name).read_text().splitlines()
    return [l.split("#")[0].strip() for l in lines if l.split("#")[0].strip()]


def strip_jsonc(text):
    """drop // and /* */ comments and trailing commas outside strings"""
    out = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', lambda m: m[0] if m[0][0] == '"' else "", text, flags=re.S)
    return re.sub(r",(\s*[}\]])", r"\1", out)


def test_stow_list_matches_repo_folders():
    dirs = {p.name for p in REPO.iterdir() if p.is_dir() and not p.name.startswith(".")} - NOT_PACKAGES
    assert set(stow_packages()) == dirs


def test_package_lists_have_no_duplicates():
    allp = package_list("repo.txt") + package_list("aur.txt")
    assert len(allp) == len(set(allp))


def test_found_scripts():
    assert len(BASH) > 10 and len(PYTHON) > 5


@pytest.mark.parametrize("path", BASH, ids=lambda p: str(p.relative_to(REPO)))
def test_bash_syntax(path):
    r = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@pytest.mark.skipif(not shutil.which("shellcheck"), reason="shellcheck not installed")
def test_shellcheck_errors():
    r = subprocess.run(["shellcheck", "-S", "error", *map(str, BASH + [REPO / "install.sh"])],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


@pytest.mark.parametrize("path", PYTHON, ids=lambda p: str(p.relative_to(REPO)))
def test_python_compiles(path):
    compile(path.read_text(), str(path), "exec")


def test_executables_are_executable():
    bad = [str(p.relative_to(REPO)) for p in BASH + PYTHON if not os.access(p, os.X_OK)]
    assert not bad


def test_eww_scss_is_ascii():
    # any non-ASCII byte (even in a comment) makes eww emit @charset, which GTK rejects
    for p in (REPO / "eww/.config/eww").glob("*.scss"):
        if p.name == "eww.scss":
            continue                                      # generated
        bad = [i + 1 for i, l in enumerate(p.read_text().splitlines()) if not l.isascii()]
        assert not bad, f"{p.name}: non-ASCII on lines {bad}"


def test_config_sources_parse():
    for f in tracked_files("swaync") + tracked_files("waybar"):
        p = REPO / f
        if p.suffix == ".json":
            json.loads(p.read_text())
        elif p.suffix == ".jsonc":
            json.loads(strip_jsonc(p.read_text()))
    for pkg in stow_packages():
        for f in tracked_files(pkg):
            if f.endswith(".toml"):
                tomllib.loads((REPO / f).read_text())


def test_no_private_files_in_repo():
    tracked = subprocess.run(["git", "-C", str(REPO), "ls-files", "-co", "--exclude-standard"],
                             capture_output=True, text=True).stdout.splitlines()
    leaks = [f for f in tracked if re.search(r"gcal/urls|spotify-player/client_id|\.env$|id_(rsa|ed25519)", f)]
    assert not leaks
    ics = re.compile(r"calendar/ical/[^/\s]+/private-")
    hits = [f for f in tracked if (REPO / f).is_file() and (REPO / f).stat().st_size < 2_000_000
            and ics.search((REPO / f).read_text(errors="ignore"))]
    assert not hits, f"secret calendar address in {hits}"



def test_no_hardcoded_home_or_personal_details():
    """The repo is public and must deploy for any username: no /home/<name> paths, no personal details."""
    files = [f for f in subprocess.run(["git", "-C", str(REPO), "ls-files", "-co", "--exclude-standard"],
                                       capture_output=True, text=True).stdout.splitlines()
             if (REPO / f).is_file() and not f.startswith("tests/")]
    bad = re.compile(r"/home/[a-z_][a-z0-9_-]*/|([0-9A-F]{2}:){5}[0-9A-F]{2}|BEGIN [A-Z ]*PRIVATE KEY")
    hits = []
    for f in files:
        text = (REPO / f).read_text(errors="ignore")
        hits += [f"{f}:{n}: {l.strip()[:80]}" for n, l in enumerate(text.splitlines(), 1)
                 if bad.search(l) and "inkscape:" not in l]   # upstream svg export metadata
    assert not hits, "\n".join(hits)

# ---- machine checks ---------------------------------------------------------------------------

@pytest.mark.machine
@pytest.mark.skipif(not shutil.which("pacman"), reason="not Arch")
def test_packages_installed():
    want = package_list("repo.txt") + package_list("aur.txt")
    missing = [p for p in want if subprocess.run(["pacman", "-Q", p], capture_output=True).returncode]
    missing = [p for p in missing if subprocess.run(["pacman", "-Qg", p], capture_output=True).returncode]
    assert not missing, f"not installed (run ./install.sh): {' '.join(missing)}"


@pytest.mark.machine
@pytest.mark.skipif(not shutil.which("stow"), reason="stow not installed")
@pytest.mark.parametrize("pkg", stow_packages())
def test_stow_links_in_place(pkg):
    r = subprocess.run(["stow", "-n", "-v", "-d", str(REPO), "-t", os.path.expanduser("~"), pkg],
                       capture_output=True, text=True)
    out = r.stdout + r.stderr
    assert r.returncode == 0 and "LINK:" not in out, f"stow -R -t ~ {pkg} needed:\n{out}"


@pytest.mark.machine
def test_theme_wallpapers_present():
    missing = set()
    for t in (REPO / "rice/.config/rice/themes").glob("*/theme.toml"):
        for img in re.findall(r'"(~/[^"]+\.(?:jpe?g|png))"', t.read_text()):
            if not Path(os.path.expanduser(img)).exists():
                missing.add(img)
    assert not missing, f"wallpapers the themes need: {sorted(missing)}"


@pytest.mark.machine
@pytest.mark.skipif(not shutil.which("Hyprland"), reason="Hyprland not installed")
def test_hyprland_config_verifies():
    conf = Path(os.path.expanduser("~/.config/hypr/hyprland.lua"))
    if not conf.exists():
        pytest.skip("hypr not stowed")
    r = subprocess.run(["Hyprland", "--verify-config", "-c", str(conf)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and "config ok" in r.stdout, r.stdout[-2000:]
