#!/usr/bin/env python3
"""Data for the dashboard's habits and anki tabs (prints eww `literal` markup).

dash.py habits            habits tab
dash.py anki              anki tab (via the AnkiConnect add-on, http://127.0.0.1:8765)
dash.py list              habit<TAB>done-today(0/1)<TAB>streak   (for ~/.local/bin/habit)
dash.py toggle NAME       tick/untick NAME for today
dash.py add NAME | remove NAME
dash.py sync-sleep        copy the iPhone sleep log into daily-note properties
Habits live in Obsidian: each one is a checkbox property in the daily note
(<vault>/Sententia/YYYY-MM-DD.md, e.g. `meditation: true`). Only the habit LIST is kept in
~/.local/share/habits/habits.json. Sleep: an iOS Shortcut appends "YYYY-MM-DD, hours" lines to
<vault>/Health/Sleep log.md (Obsidian Sync brings it here); sync-sleep writes `sleep: 7.4`.
"""
import datetime as dt, json, os, re, sys, urllib.request

DATA = os.path.expanduser(os.environ.get("HABITS_FILE", "~/.local/share/habits/habits.json"))
VAULT = os.path.expanduser(os.environ.get("VAULT", "~/Documents/Caligan-Remote"))
DAILY = os.path.join(VAULT, "Sententia")
SLEEP_LOG = os.path.join(VAULT, "Health", "Sleep log.md")
WEEKS = 20
TODAY = dt.date.today()
CHECK_ON, CHECK_OFF = "\U000F05E0", "\U000F0130"   # nf-md check-circle / circle-outline
ICONS = [("stud|learn|class|school", "󰑴"), ("gym|lift|exercis|workout|train", "󱅝"), ("run|walk|step", "󰖃"),
         ("read|book", "󰂺"), ("anki|flash|card", "󰘸"), ("water|drink", "󰖌"), ("medit|breath", "󰚀"),
         ("code|program|leet", "󰅩"), ("sleep|bed", "󰒲"), ("write|journal", "󰏫"), ("guitar|piano|music", "󰝚"),
         ("japan|日本|language|duo", "󰗊"), ("clean|chore", "󰃢")]


def q(s):  # string safe inside a yuck "…" literal
    return re.sub(r'["\\$`]', "", str(s))


def icon(name):
    return next((i for pat, i in ICONS if re.search(pat, name, re.I)), "󰄲")


def key(habit):  # property name in the daily note
    return re.sub(r"[^\w-]+", "-", habit.strip().lower()).strip("-")


# properties block: "---" alone on the first line, up to the next line that is exactly "---"
# (a "---" inside a value, or a horizontal rule further down, must not end it)
FRONT = re.compile(r"---[ \t]*\r?\n(.*?)^---[ \t]*\r?$\n?", re.S | re.M)


def note(day):
    return os.path.join(DAILY, f"{day:%Y-%m-%d}.md")


def props(day):
    """flat `key: value` properties of a daily note (only what we need, no YAML lib)"""
    try:
        with open(note(day), encoding="utf-8") as f:
            text = f.read(4096)
    except OSError:
        return {}
    m = FRONT.match(text)
    if not m:
        return {}
    return {k.strip(): v.strip().strip("\"'") for k, v in
            (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l and not l.startswith((" ", "-")))}


def set_prop(day, k, v):
    """set one property in a daily note, creating the note / properties block if needed"""
    path = note(day)
    try:
        text = open(path, encoding="utf-8").read()
    except FileNotFoundError:
        text = ""
    line = f"{k}: {v}"
    m = FRONT.match(text)
    if m:
        body = m.group(1).rstrip("\r\n")
        if re.search(rf"^{re.escape(k)}:.*$", body, re.M):
            if re.search(rf"^{re.escape(k)}:\s*{re.escape(str(v))}\s*$", body, re.M):
                return
            body = re.sub(rf"^{re.escape(k)}:.*$", lambda _: line, body, count=1, flags=re.M)
        else:
            body = (body + "\n" if body else "") + line
        text = f"---\n{body}\n---\n" + text[m.end():]
    else:
        text = f"---\n{line}\n---\n" + text
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    open(tmp, "w", encoding="utf-8").write(text)
    os.replace(tmp, path)


def history(days=7 * WEEKS + 7):
    return {TODAY - dt.timedelta(days=i): props(TODAY - dt.timedelta(days=i)) for i in range(days)}


def load():
    try:
        hs = json.load(open(DATA)).get("habits", [])
    except (OSError, ValueError):
        hs = []
    hist = history()
    done = {h: [d.isoformat() for d, p in hist.items() if p.get(key(h), "").lower() == "true"] for h in hs}
    return {"habits": hs, "done": done, "hist": hist}


def save(d):
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    tmp = DATA + ".tmp"
    json.dump({"habits": d["habits"]}, open(tmp, "w"), indent=1, ensure_ascii=False)
    os.replace(tmp, DATA)


def sync_sleep():
    """'YYYY-MM-DD, 7.4[, …]' lines from the phone -> `sleep: 7.4` in that day's note (last 2 weeks)"""
    try:
        lines = open(SLEEP_LOG, encoding="utf-8").read().splitlines()
    except OSError:
        return
    for l in lines:
        m = re.match(r"\s*[-*]?\s*(\d{4}-\d{2}-\d{2})\s*[,|\t ]\s*([\d.]+)", l)
        if not m:
            continue
        day = dt.date.fromisoformat(m.group(1))
        if 0 <= (TODAY - day).days <= 14 and os.path.isdir(DAILY):
            set_prop(day, "sleep", round(float(m.group(2)), 1))


def sleep_card(hist):
    hrs = {}
    for d, p in hist.items():
        try:
            hrs[d] = float(p.get("sleep", ""))
        except ValueError:
            pass
    if not hrs:
        return ""
    lvl = lambda d: 0 if d not in hrs else 1 if hrs[d] < 5.5 else 2 if hrs[d] < 6.5 else 3 if hrs[d] < 7.5 else 4
    last = hrs.get(TODAY) or hrs.get(TODAY - dt.timedelta(days=1))
    week = [hrs[d] for d in hrs if (TODAY - d).days < 7]
    avg = f"{sum(week) / len(week):.1f}h avg (7d)" if week else ""
    return (f'(box :class "card hm-card" :orientation "v" :spacing 8 :space-evenly false '
            f'(box :space-evenly false (label :class "hm-title" :hexpand true :xalign 0 '
            f':text "󰒲  sleep{f"  {last:.1f}h" if last else ""}") (label :class "dim" :text "{avg}")) '
            f'{grid(lvl)})')


def streak(days):
    s, d = 0, TODAY if TODAY.isoformat() in days else TODAY - dt.timedelta(days=1)
    while d.isoformat() in days:
        s, d = s + 1, d - dt.timedelta(days=1)
    return s


def grid(level_of):
    """WEEKS columns (Mon→Sun rows), last column = this week. level_of(date) -> 0..4"""
    start = TODAY - dt.timedelta(days=TODAY.weekday() + 7 * (WEEKS - 1))
    cols = []
    for w in range(WEEKS):
        cells = []
        for d in range(7):
            day = start + dt.timedelta(days=7 * w + d)
            cls = "future" if day > TODAY else f"l{level_of(day)}"
            if day == TODAY:
                cls += " today"
            cells.append(f'(box :class "hm-cell {cls}" :tooltip "{day:%a %d %b}")')
        cols.append(f'(box :orientation "v" :spacing 3 :space-evenly false {" ".join(cells)})')
    return f'(box :class "hm" :spacing 3 :space-evenly false {" ".join(cols)})'


def habits_tab():
    sync_sleep()
    d = load()
    hs = d["habits"]
    sleep = sleep_card(d["hist"])
    if not hs and not sleep:
        return ('(box :class "card empty" :orientation "v" :valign "center" :spacing 8 '
                '(label :class "big-icon" :text "󰄲") '
                '(label :class "empty-title" :text "No habits yet") '
                '(label :class "dim" :text "Super+u → “+ new habit” to add one, then tick it off each day"))')
    rows, maps = [], [sleep] if sleep else []
    for h in hs:
        days = set(d["done"].get(h, []))
        done = TODAY.isoformat() in days
        n7 = sum((TODAY - dt.timedelta(days=i)).isoformat() in days for i in range(7))
        rows.append(
            f'(button :class "habit {"done" if done else ""}" :onclick "scripts/dash.py toggle \'{q(h)}\' && scripts/dash.py refresh habits" '
            f'(box :spacing 10 :space-evenly false (label :class "h-icon" :text "{icon(h)}") '
            f'(label :class "h-name" :hexpand true :xalign 0 :text "{q(h)}") '
            f'(label :class "h-streak" :text "{"󰈸 " + str(streak(days)) if streak(days) else ""}") '
            f'(label :class "h-check" :text "{CHECK_ON if done else CHECK_OFF}")))')
        maps.append(f'(box :class "card hm-card" :orientation "v" :spacing 8 :space-evenly false '
                    f'(box :space-evenly false (label :class "hm-title" :hexpand true :xalign 0 :text "{icon(h)}  {q(h)}") '
                    f'(label :class "dim" :text "{n7}/7 this week")) '
                    f'{grid(lambda day: 4 if day.isoformat() in days else 0)})')
    pairs = [f'(box :spacing 14 :space-evenly false {" ".join(maps[i:i + 2])})' for i in range(0, len(maps), 2)]
    return (f'(box :spacing 16 :space-evenly false '
            f'(box :class "card habit-list" :orientation "v" :spacing 6 :space-evenly false :width 270 '
            f'(label :class "section" :xalign 0 :text "today  {TODAY:%a %d %b}") {" ".join(rows)} '
            f'(label :class "dim hint" :xalign 0 :text "click to tick · Super+u from anywhere")) '
            f'(scroll :vscroll true :hscroll false :height 380 :hexpand true '
            f'(box :orientation "v" :spacing 14 :space-evenly false {" ".join(pairs)})))')


def anki(action, **params):
    req = json.dumps({"action": action, "version": 6, "params": params}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765", req), timeout=1.5))
    if r.get("error"):
        raise RuntimeError(r["error"])
    return r["result"]


def anki_tab():
    installed = any(os.access(os.path.join(p, "anki"), os.X_OK) for p in os.environ.get("PATH", "").split(":"))
    try:
        decks = anki("deckNamesAndIds")
    except Exception:
        steps = ("Install Anki:  yay -S anki-bin" if not installed else
                 "Start Anki · needs the AnkiConnect add-on (Tools → Add-ons → Get Add-ons → 2055492159)")
        btn = ('(button :class "pill" :onclick "scripts/toggle.sh close; setsid -f anki >/dev/null 2>&1" "  open Anki")'
               if installed else "")
        return (f'(box :class "card empty" :orientation "v" :valign "center" :spacing 10 '
                f'(label :class "big-icon" :text "󰘸") (label :class "empty-title" :text "Anki isn’t running") '
                f'(label :class "dim" :text "{q(steps)}") {btn})')
    stats = anki("getDeckStats", decks=list(decks))
    top = [s for s in stats.values() if "::" not in s["name"]] or list(stats.values())
    due = sum(s["review_count"] + s["learn_count"] for s in top)
    new = sum(s["new_count"] for s in top)
    today = anki("getNumCardsReviewedToday")
    byday = {d: n for d, n in anki("getNumCardsReviewedByDay")}
    busiest = max(byday.values(), default=1) or 1
    lvl = lambda day: (0 if not byday.get(day.isoformat()) else 1 + min(3, int(3 * byday[day.isoformat()] / busiest)))
    s, d = 0, TODAY if byday.get(TODAY.isoformat()) else TODAY - dt.timedelta(days=1)
    while byday.get(d.isoformat()):
        s, d = s + 1, d - dt.timedelta(days=1)
    deck_rows = " ".join(
        f'(button :class "deck" :onclick "scripts/toggle.sh close; scripts/dash.py review \'{q(x["name"])}\'" '
        f'(box :space-evenly false :spacing 8 (label :class "d-name" :hexpand true :xalign 0 :limit-width 22 :text "{q(x["name"])}") '
        f'(label :class "d-new" :text "{x["new_count"]}") (label :class "d-learn" :text "{x["learn_count"]}") '
        f'(label :class "d-rev" :text "{x["review_count"]}")))'
        for x in sorted(top, key=lambda x: -(x["review_count"] + x["learn_count"]))[:7])
    num = lambda v, label, cls: (f'(box :class "card num {cls}" :orientation "v" :space-evenly false '
                                 f'(label :class "n" :text "{v}") (label :class "dim" :text "{label}"))')
    return (f'(box :spacing 16 :space-evenly false '
            f'(box :orientation "v" :spacing 12 :space-evenly false :width 340 '
            f'(box :spacing 12 {num(due, "due", "due")} {num(new, "new", "new")} {num(today, "done today", "done")}) '
            f'(box :class "card decks" :orientation "v" :spacing 4 :space-evenly false '
            f'(box :space-evenly false :spacing 8 (label :class "section" :hexpand true :xalign 0 :text "decks") '
            f'(label :class "d-new" :text "new") (label :class "d-learn" :text "lrn") (label :class "d-rev" :text "due")) {deck_rows})) '
            f'(box :class "card hm-card" :orientation "v" :spacing 10 :space-evenly false :hexpand true '
            f'(box :space-evenly false (label :class "hm-title" :hexpand true :xalign 0 :text "󰘸  reviews") '
            f'(label :class "dim" :text "󰈸 {s} day streak")) {grid(lvl)}))')


def main():
    a = sys.argv[1:]
    if a == ["habits"]:
        print(habits_tab())
    elif a == ["anki"]:
        print(anki_tab())
    elif a == ["list"]:
        d = load()
        for h in d["habits"]:
            days = set(d["done"].get(h, []))
            print(f"{h}\t{int(TODAY.isoformat() in days)}\t{streak(days)}")
    elif len(a) == 2 and a[0] in ("toggle", "add", "remove"):
        d, h = load(), a[1].strip()
        if a[0] == "add" and h and h not in d["habits"]:
            d["habits"].append(h)
        elif a[0] == "remove" and h in d["habits"]:
            d["habits"].remove(h)
        elif a[0] == "toggle" and h in d["habits"]:
            set_prop(TODAY, key(h), "false" if TODAY.isoformat() in d["done"][h] else "true")
            return
        save(d)
    elif a == ["sync-sleep"]:
        sync_sleep()
    elif len(a) == 2 and a[0] == "refresh" and a[1] in ("habits", "anki"):
        import subprocess
        content = habits_tab() if a[1] == "habits" else anki_tab()
        subprocess.run(["eww", "update", f"{a[1]}_yuck={content}"])
    elif len(a) == 2 and a[0] == "review":
        try:
            anki("guiDeckReview", name=a[1])
        except Exception:
            os.system("setsid -f anki >/dev/null 2>&1")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
