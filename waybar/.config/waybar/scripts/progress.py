#!/usr/bin/env python3
"""Waybar module: progress bars for personal projects.

The data lives outside this (public) repo, in $PROGRESS_FILE or ~/.local/share/progress/projects.json:

    {"projects": [{"name": "proj", "percent": 13, "note": "what's happening now",
                   "detail": ["done: ...", "next: ..."], "open": "kitty nvim ~/proj/TASKS.md",
                   "updated": "2026-12-21"}]}

The first project is shown in the bar; every project is listed in the tooltip.

    progress.py                            print the module JSON (waybar runs this)
    progress.py set NAME PERCENT [NOTE]    add/update a project (moved to the front) and refresh the bar
    progress.py --open                     run the first project's "open" command (bar click)

No data file, or no projects: empty text, so waybar hides the module.
"""
import datetime
import html
import json
import os
import subprocess
import sys
from pathlib import Path

SIGNAL = 11  # waybar "signal": 11  ->  pkill -RTMIN+11 waybar refreshes the module at once
CELLS = 10


def data_file() -> Path:
    if os.environ.get("PROGRESS_FILE"):
        return Path(os.environ["PROGRESS_FILE"])
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return Path(base) / "progress" / "projects.json"


def load() -> list[dict]:
    try:
        return json.loads(data_file().read_text()).get("projects", [])
    except (OSError, ValueError):
        return []


def clamp(p) -> int:
    try:
        return max(0, min(100, round(float(p))))
    except (TypeError, ValueError):
        return 0


def bar(pct: int) -> str:
    full = round(pct * CELLS / 100)
    if pct > 0 and full == 0:
        full = 1  # anything started shows at least one cell
    return "▰" * full + "▱" * (CELLS - full)  # ▰ ▱


def level(pct: int) -> str:
    return "done" if pct >= 100 else "high" if pct >= 67 else "mid" if pct >= 34 else "low"


def module() -> dict:
    projects = load()
    if not projects:
        return {"text": "", "tooltip": "", "class": "empty"}
    top = projects[0]
    pct = clamp(top.get("percent"))
    text = f"\uf0ae {html.escape(str(top.get('name', '?')))} {bar(pct)} {pct}%"  # nf-fa-tasks
    lines = []
    for p in projects:
        q = clamp(p.get("percent"))
        lines.append(f"<b>{html.escape(str(p.get('name', '?')))}</b>  {bar(q)} {q}%")
        if p.get("note"):
            lines.append(html.escape(str(p["note"])))
        lines += [f"  {html.escape(str(d))}" for d in p.get("detail", [])]
        if p.get("updated"):
            lines.append(f"<small>updated {html.escape(str(p['updated']))}</small>")
        lines.append("")
    return {"text": text, "tooltip": "\n".join(lines).strip(), "class": level(pct), "percentage": pct}


def refresh() -> None:
    try:
        subprocess.run(["pkill", f"-RTMIN+{SIGNAL}", "-x", "waybar"], check=False)
    except OSError:
        pass


def set_project(name: str, percent: str, note: str | None) -> None:
    projects = load()
    old = next((p for p in projects if p.get("name") == name), {})
    new = dict(old, name=name, percent=clamp(percent), updated=datetime.date.today().isoformat())
    if note is not None:
        new["note"] = note
    projects = [new] + [p for p in projects if p.get("name") != name]
    f = data_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(json.dumps({"projects": projects}, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(f)
    refresh()


def open_first() -> None:
    projects = load()
    cmd = projects[0].get("open") if projects else None
    if cmd:
        subprocess.Popen(cmd, shell=True, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main(argv: list[str]) -> int:
    if argv[:1] == ["set"] and len(argv) in (3, 4):
        set_project(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
        return 0
    if argv == ["--open"]:
        open_first()
        return 0
    if argv:
        print(__doc__, file=sys.stderr)
        return 2
    print(json.dumps(module(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
