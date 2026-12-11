#!/usr/bin/env python3
"""Upcoming events for the dashboard (prints eww `literal` markup).

Reads Google Calendar's "Secret address in iCal format" links, one per line, from
~/.local/share/gcal/urls (private: not in the dotfiles repo). Lines starting with # are ignored.
Each feed is cached in ~/.cache/gcal/ and re-downloaded when older than 10 minutes.
Handles all-day/timed events, time zones, RRULE repeats, EXDATE and moved/cancelled instances.

gcal.py            agenda card (next 7 days, or the day picked in the month grid)
gcal.py month      month grid with event dots
gcal.py nav N | select YYYY-MM-DD | reset    clicks: update the view and push both widgets to eww
gcal.py --list     plain text, for debugging
"""
import datetime as dt, hashlib, os, re, sys, time, urllib.request
from zoneinfo import ZoneInfo
from dateutil.rrule import rrulestr

URLS = os.path.expanduser(os.environ.get("GCAL_URLS", "~/.local/share/gcal/urls"))
CACHE = os.path.expanduser("~/.cache/gcal")
MAX_AGE, DAYS, LINES = 600, 7, 5     # LINES: day headings + events that fit under the month calendar
def _local_zone():
    """the system's IANA zone (DST-aware), not a fixed UTC offset: repeats must follow DST"""
    try:
        return ZoneInfo(os.path.realpath("/etc/localtime").split("zoneinfo/", 1)[1])
    except Exception:
        return dt.datetime.now().astimezone().tzinfo


LOCAL = _local_zone()
NOW = dt.datetime.now(LOCAL)


def q(s):  # string safe inside a yuck "…" literal
    return re.sub(r'["\\$`]', "", str(s)).replace("\n", " ")


def feeds():
    try:
        return [l.strip() for l in open(URLS) if l.strip() and not l.lstrip().startswith("#")]
    except OSError:
        return None


def fetch(url):
    os.makedirs(CACHE, exist_ok=True)
    path = f"{CACHE}/{hashlib.sha1(url.encode()).hexdigest()[:12]}.ics"
    fresh = os.path.exists(path) and time.time() - os.path.getmtime(path) < MAX_AGE
    if not fresh:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dashboard-calendar/1.0"})
            data = urllib.request.urlopen(req, timeout=8).read()
            if b"BEGIN:VCALENDAR" in data:
                open(path + ".tmp", "wb").write(data)
                os.replace(path + ".tmp", path)
        except Exception:
            pass                       # offline: fall back to the last good copy
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None


def unfold(text):
    return re.sub(r"\r?\n[ \t]", "", text).splitlines()


def parse_dt(value, params):
    """-> (zone-aware datetime in the event's own zone, all_day); converted to local only after
    repeats are expanded, so a 20:00 New York event stays 20:00 across DST changes"""
    value = value.strip()
    if params.get("VALUE") == "DATE" or re.fullmatch(r"\d{8}", value):
        d = dt.datetime.strptime(value[:8], "%Y%m%d")
        return d.replace(tzinfo=LOCAL), True
    d = dt.datetime.strptime(value.rstrip("Z")[:15], "%Y%m%dT%H%M%S")
    if value.endswith("Z"):
        d = d.replace(tzinfo=dt.timezone.utc)
    elif "TZID" in params:
        try:
            d = d.replace(tzinfo=ZoneInfo(params["TZID"].strip('"')))
        except Exception:
            d = d.replace(tzinfo=LOCAL)
    else:
        d = d.replace(tzinfo=LOCAL)
    return d, False


def events(text):
    """VEVENTs as dicts: start, end, all_day, summary, uid, rrule, exdates, rid, cancelled"""
    out, cur = [], None
    for line in unfold(text):
        if line == "BEGIN:VEVENT":
            cur = {"exdates": []}
        elif line == "END:VEVENT" and cur is not None:
            if "start" in cur:
                out.append(cur)
            cur = None
        elif cur is not None and ":" in line:
            head, value = line.split(":", 1)
            name, *ps = head.split(";")
            params = dict(p.split("=", 1) for p in ps if "=" in p)
            try:
                if name == "DTSTART":
                    cur["start"], cur["all_day"] = parse_dt(value, params)
                elif name == "DTEND":
                    cur["end"], _ = parse_dt(value, params)
                elif name == "SUMMARY":
                    cur["summary"] = value.replace("\\,", ",").replace("\\;", ";").replace("\\n", " ")
                elif name == "UID":
                    cur["uid"] = value
                elif name == "RRULE":
                    cur["rrule"] = value
                elif name == "EXDATE":
                    cur["exdates"] += [parse_dt(v, params)[0] for v in value.split(",")]
                elif name == "RECURRENCE-ID":
                    cur["rid"] = parse_dt(value, params)[0]
                elif name == "STATUS" and value.strip() == "CANCELLED":
                    cur["cancelled"] = True
            except ValueError:
                pass
    return out


def expand(evs, lo, hi):
    """concrete (start, end, all_day, summary) occurrences overlapping [lo, hi)"""
    moved = {(e.get("uid"), e["rid"]) for e in evs if "rid" in e}
    occ = []
    for e in evs:
        dur = e.get("end", e["start"] + (dt.timedelta(days=1) if e["all_day"] else dt.timedelta(hours=1))) - e["start"]
        if "rrule" in e and "rid" not in e:
            rule = e["rrule"]
            # dateutil wants UNTIL in UTC when the start is zone-aware
            rule = re.sub(r"UNTIL=(\d{8})(?!T)", r"UNTIL=\1T235959Z", rule)
            rule = re.sub(r"UNTIL=(\d{8}T\d{6})(?!Z)", r"UNTIL=\1Z", rule)
            try:
                starts = rrulestr(f"RRULE:{rule}", dtstart=e["start"]).between(lo - dur, hi, inc=True)
            except (ValueError, TypeError):
                starts = [e["start"]]
            ex = set(e["exdates"])
            starts = [s for s in starts if s not in ex and (e.get("uid"), s) not in moved]
        else:
            starts = [e["start"]]
        if e.get("cancelled"):
            continue
        for s in starts:
            if s < hi and s + dur > lo:
                occ.append((s.astimezone(LOCAL), (s + dur).astimezone(LOCAL), e["all_day"],
                            e.get("summary", "(no title)"), "FREQ=DAILY" in e.get("rrule", "")))
    return occ


def occurrences(lo, hi):
    """(start, end, all_day, title, calendar index, daily) for every event overlapping [lo, hi).
    daily = repeats every day (e.g. Sleep): no dots, not in "upcoming", only in a picked day's list"""
    out = []
    for i, url in enumerate(feeds() or []):
        text = fetch(url)
        if text:
            out += [(s, e, ad, t, i, daily) for s, e, ad, t, daily in expand(events(text), lo, hi)]
    return sorted(out, key=lambda x: (x[0].date(), not x[2], x[0]))


def midnight(d):
    return dt.datetime.combine(d, dt.time(), LOCAL)


def upcoming():
    lo = midnight(NOW.date())
    return [o for o in occurrences(lo, lo + dt.timedelta(days=DAYS)) if o[1] > NOW and not o[5]]   # hide what's over


def days_of(o):
    """dates an occurrence marks: all-day / multi-day spans mark every day; a timed event shorter than
    a day (e.g. 20:00-05:00 sleep) marks only the day it starts"""
    s, e = o[0].date(), (o[1] - dt.timedelta(seconds=1)).date()
    if not o[2] and o[1] - o[0] < dt.timedelta(days=1):
        return [s]
    return [s + dt.timedelta(days=k) for k in range(max(0, (e - s).days) + 1)]


# ---- view state shared by the month grid and the agenda (month offset, selected day) ----
VIEW = f"{CACHE}/view.json"


def view():
    import json
    try:
        v = json.load(open(VIEW))
        return int(v.get("off", 0)), dt.date.fromisoformat(v.get("sel") or NOW.date().isoformat())
    except (OSError, ValueError):
        return 0, NOW.date()


def set_view(off, sel):
    import json
    os.makedirs(CACHE, exist_ok=True)
    json.dump({"off": off, "sel": sel.isoformat()}, open(VIEW, "w"))


def day_label(d):
    today = NOW.date()
    return "Today" if d == today else "Tomorrow" if d == today + dt.timedelta(days=1) else d.strftime("%a %d")


def ev_row(s, e, all_day, title, i, daily=False):
    when = "all day" if all_day else ("now" if s <= NOW < e else s.strftime("%H:%M"))
    return (f'(box :class "ag-row" :space-evenly false :spacing 8 '
            f'(box :class "ag-dot c{i % 4}" :valign "center") '
            f'(label :class "ag-time" :xalign 0 :text "{when}") '
            f'(label :class "ag-title" :xalign 0 :hexpand true :limit-width 24 :text "{q(title)}"))')


def agenda():
    fs = feeds()
    if not fs:
        return ('(box :class "card agenda" :orientation "v" :space-evenly false :spacing 6 '
                '(label :class "section" :xalign 0 :text "upcoming") '
                '(label :class "dim" :xalign 0 :text "Google Calendar is not set up yet.") '
                '(label :class "dim" :xalign 0 :text "link goes in ~/.local/share/gcal/urls"))')
    _, sel = view()
    if sel != NOW.date():                         # a day picked in the month grid: just that day
        evs = [o for o in occurrences(midnight(sel), midnight(sel + dt.timedelta(days=1))) if sel in days_of(o)]
        title, rows = sel.strftime("%A %d %B"), []
        for o in evs[:LINES]:
            rows.append(ev_row(*o))
        if not rows:
            rows = ['(label :class "dim" :xalign 0 :text "nothing that day")']
        more = len(evs) - min(len(evs), LINES)
    else:                                         # today: the next 7 days, grouped by day
        evs = upcoming()
        title, rows, last, shown = "upcoming", [], None, 0
        for o in evs:
            need = 2 if o[0].date() != last else 1
            if len(rows) + need > LINES:
                break
            shown += 1
            if o[0].date() != last:
                last = o[0].date()
                rows.append(f'(label :class "ag-day" :xalign 0 :text "{day_label(last)}")')
            rows.append(ev_row(*o))
        if not rows:
            rows = ['(label :class "dim" :xalign 0 :text "nothing in the next 7 days")']
        more = len(evs) - shown
    tail = f'(label :class "dim" :xalign 1 :text "+{more} more")' if more > 0 else ""
    return (f'(box :class "card agenda" :orientation "v" :space-evenly false :spacing 4 '
            f'(label :class "section" :xalign 0 :text "{title}") {" ".join(rows)} {tail})')


def month():
    """6x7 month grid (Sunday first) with up to 3 event dots per day; click a day to list it below"""
    off, sel = view()
    first = NOW.date().replace(day=1)
    y, m = divmod(first.month - 1 + off, 12)
    first = first.replace(year=first.year + y, month=m + 1)
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)       # back to Sunday
    marks = {}
    for o in occurrences(midnight(start), midnight(start + dt.timedelta(days=42))):
        for d in ([] if o[5] else days_of(o)):
            marks.setdefault(d, []).append(o[4])
    rows = []
    for w in range(6):
        cells = []
        for k in range(7):
            d = start + dt.timedelta(days=7 * w + k)
            cls = ["mc-day"]
            if d.month != first.month: cls.append("other")
            if d == NOW.date(): cls.append("today")
            if d == sel and sel != NOW.date(): cls.append("sel")
            cals = marks.get(d, [])
            dots = " ".join(f'(box :class "mc-dot c{c % 4}")' for c in cals[:3]) if cals else ""
            cells.append(f'(button :class "{" ".join(cls)}" :onclick "scripts/gcal.py select {d.isoformat()}" '
                         f'(box :orientation "v" :space-evenly false (label :class "mc-num" :text "{d.day}") '
                         f'(box :class "mc-dots" :halign "center" :space-evenly false :spacing 2 {dots})))')
        rows.append(f'(box :class "mc-week" :space-evenly true {" ".join(cells)})')
    names = " ".join(f'(label :class "mc-wd" :text "{n}")' for n in ("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"))
    return (f'(box :class "card mcal" :orientation "v" :space-evenly false :spacing 2 '
            f'(box :class "mc-head" :space-evenly false '
            f'(button :class "mc-nav" :onclick "scripts/gcal.py nav -1" "\U000F0141") '
            f'(button :class "mc-title" :hexpand true :onclick "scripts/gcal.py reset" "{first:%B %Y}") '
            f'(button :class "mc-nav" :onclick "scripts/gcal.py nav 1" "\U000F0142")) '
            f'(box :class "mc-names" :space-evenly true {names}) {" ".join(rows)})')


def push():
    """re-render both widgets in the running eww"""
    import subprocess
    subprocess.run(["eww", "update", f"month_yuck={month()}", f"gcal_yuck={agenda()}"], capture_output=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--list"]:
        for s, e, ad, t, i, _ in upcoming():
            print(f"{s:%a %d %H:%M}  {'all-day ' if ad else ''}{t}")
    elif a == ["month"]:
        print(month())
    elif a[:1] == ["nav"] and len(a) == 2:        # ‹ / › : change month, keep the selection
        off, sel = view()
        set_view(off + int(a[1]), sel)
        push()
    elif a[:1] == ["select"] and len(a) == 2:      # click a day (clicking it again goes back to today)
        off, sel = view()
        d = dt.date.fromisoformat(a[1])
        set_view(off, NOW.date() if d == sel else d)
        push()
    elif a == ["reset"]:                          # this month, today (dashboard opened / title clicked)
        set_view(0, NOW.date())
        push()
    else:
        print(agenda())
