"""Shared helpers. Run the suite with `nix develop -c pytest` (or plain `pytest` if the deps are installed)."""
import importlib.machinery, importlib.util, os, shutil, stat, subprocess, sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True        # importing scripts must not drop __pycache__ into the repo or ~/.local/bin

REPO = Path(__file__).resolve().parent.parent


def load_script(path, name):
    """Import a script file (with or without .py) as a module, without running its CLI."""
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def tracked_files(pkg):
    """Files a fresh clone would have for a stow package (tracked + new, minus gitignored/generated)."""
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-co", "--exclude-standard", pkg],
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return [f for f in out if f and (REPO / f).is_file()]


def stow_packages():
    lines = (REPO / "packages/stow.txt").read_text().splitlines()
    return [l.strip() for l in lines if l.strip() and not l.lstrip().startswith("#")]


@pytest.fixture
def fresh_home(tmp_path, monkeypatch):
    """A temporary $HOME laid out the way `stow` would after a fresh clone (copies, not links)."""
    home = tmp_path / "home"
    for pkg in stow_packages():
        for f in tracked_files(pkg):
            dst = home / Path(f).relative_to(pkg)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / f, dst, follow_symlinks=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("VAULT", str(tmp_path / "no-vault"))
    return home


@pytest.fixture
def fake_bin(tmp_path, monkeypatch):
    """Directory put first on PATH; call make(name, body) to add a fake command."""
    d = tmp_path / "bin"
    d.mkdir()
    monkeypatch.setenv("PATH", f"{d}{os.pathsep}{os.environ['PATH']}")

    def make(name, body):
        p = d / name
        p.write_text("#!/bin/bash\n" + body + "\n")
        p.chmod(p.stat().st_mode | stat.S_IEXEC)
        return p
    return make
