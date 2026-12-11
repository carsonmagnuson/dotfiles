"""Calendar parser behind the dashboard's month grid and agenda (eww/scripts/gcal.py)."""
import datetime as dt
from zoneinfo import ZoneInfo

import pytest

from conftest import REPO, load_script

NY = ZoneInfo("America/New_York")


@pytest.fixture
def gcal(tmp_path, monkeypatch):
    g = load_script(REPO / "eww/.config/eww/scripts/gcal.py", "gcal")
    monkeypatch.setattr(g, "LOCAL", NY)                      # results must not depend on this machine's zone
    monkeypatch.setattr(g, "NOW", dt.datetime(2026, 6, 10, 9, 0, tzinfo=NY))
    monkeypatch.setattr(g, "CACHE", str(tmp_path / "cache"))
    monkeypatch.setattr(g, "VIEW", str(tmp_path / "cache/view.json"))
    monkeypatch.setattr(g, "URLS", str(tmp_path / "urls"))
    return g


def cal(*events):
    body = "".join(f"BEGIN:VEVENT\r\n{e.strip()}\r\nEND:VEVENT\r\n" for e in events)
    return f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\n{body}END:VCALENDAR\r\n"


def occ(g, text, lo, hi):
    lo = dt.datetime(*lo, tzinfo=NY)
    hi = dt.datetime(*hi, tzinfo=NY)
    return sorted(g.expand(g.events(text), lo, hi))


def starts(rows):
    return [(s.month, s.day, s.hour, s.minute) for s, *_ in rows]


WEEKLY = """UID:weekly-1
SUMMARY:Standup
DTSTART;TZID=America/New_York:20260601T100000
DTEND;TZID=America/New_York:20260601T103000
RRULE:FREQ=WEEKLY;BYDAY=MO;UNTIL=20260629"""


def test_tzid_event_is_converted_to_local(gcal):
    text = cal("UID:a\nSUMMARY:London call\nDTSTART;TZID=Europe/London:20260610T150000\n"
               "DTEND;TZID=Europe/London:20260610T160000")
    (s, e, all_day, title, daily), = occ(gcal, text, (2026, 6, 1), (2026, 7, 1))
    assert (s.hour, e.hour, all_day, title, daily) == (10, 11, False, "London call", False)


def test_utc_event(gcal):
    (s, *_), = occ(gcal, cal("UID:b\nSUMMARY:x\nDTSTART:20260610T120000Z\nDTEND:20260610T130000Z"),
                   (2026, 6, 1), (2026, 7, 1))
    assert s.utcoffset() == dt.timedelta(hours=-4) and s.hour == 8   # EDT


def test_all_day_single_and_multi_day(gcal):
    one = cal("UID:c\nSUMMARY:Holiday\nDTSTART;VALUE=DATE:20260611\nDTEND;VALUE=DATE:20260612")
    (s, e, ad, t, daily), = occ(gcal, one, (2026, 6, 1), (2026, 7, 1))
    assert ad is True and gcal.days_of((s, e, ad, t, 0, daily)) == [dt.date(2026, 6, 11)]
    multi = cal("UID:d\nSUMMARY:Trip\nDTSTART;VALUE=DATE:20260612\nDTEND;VALUE=DATE:20260615")
    (s, e, ad, t, daily), = occ(gcal, multi, (2026, 6, 1), (2026, 7, 1))
    days = gcal.days_of((s, e, ad, t, 0, daily))
    assert [d.day for d in days] == [12, 13, 14]                       # DTEND is exclusive


def test_weekly_repeat_with_exdate_and_date_only_until(gcal):
    text = cal(WEEKLY + "\nEXDATE;TZID=America/New_York:20260615T100000")
    assert starts(occ(gcal, text, (2026, 5, 1), (2026, 8, 1))) == [
        (6, 1, 10, 0), (6, 8, 10, 0), (6, 22, 10, 0), (6, 29, 10, 0)]   # UNTIL date includes that day


def test_moved_and_cancelled_instances(gcal):
    moved = ("UID:weekly-1\nSUMMARY:Standup (moved)\nRECURRENCE-ID;TZID=America/New_York:20260608T100000\n"
             "DTSTART;TZID=America/New_York:20260609T140000\nDTEND;TZID=America/New_York:20260609T143000")
    cancelled = ("UID:weekly-1\nSUMMARY:Standup\nSTATUS:CANCELLED\n"
                 "RECURRENCE-ID;TZID=America/New_York:20260622T100000\n"
                 "DTSTART;TZID=America/New_York:20260622T100000\nDTEND;TZID=America/New_York:20260622T103000")
    rows = occ(gcal, cal(WEEKLY, moved, cancelled), (2026, 5, 1), (2026, 8, 1))
    assert starts(rows) == [(6, 1, 10, 0), (6, 9, 14, 0), (6, 15, 10, 0), (6, 29, 10, 0)]
    assert rows[1][3] == "Standup (moved)"


def test_daily_repeat_keeps_wall_clock_time_across_dst(gcal):
    sleep = ("UID:sleep\nSUMMARY:Sleep\nDTSTART;TZID=America/New_York:20261030T200000\n"
             "DTEND;TZID=America/New_York:20261031T050000\nRRULE:FREQ=DAILY")
    rows = occ(gcal, cal(sleep), (2026, 10, 30), (2026, 11, 4))
    assert [s.hour for s, *_ in rows] == [20, 20, 20, 20, 20]          # DST ends 1 Nov
    assert all(daily for *_, daily in rows)
    s, e, ad, t, daily = rows[0]
    assert gcal.days_of((s, e, ad, t, 0, daily)) == [dt.date(2026, 10, 30)]   # overnight: start day only


def test_folded_lines_and_escapes(gcal):
    text = cal("UID:f\nSUMMARY:Lunch\\, then\r\n  a walk\\; maybe\nDTSTART:20260610T160000Z")
    (*_, title, _), = occ(gcal, text, (2026, 6, 1), (2026, 7, 1))
    assert title == "Lunch, then a walk; maybe"


def test_bad_lines_are_ignored(gcal):
    text = cal("UID:g\nSUMMARY:ok\nDTSTART:20260610T160000Z\nDTEND:garbage\nX-FOO;bar:baz")
    assert len(occ(gcal, text, (2026, 6, 1), (2026, 7, 1))) == 1


def test_feeds_upcoming_and_widgets(gcal, tmp_path):
    ics = tmp_path / "cal.ics"
    sleep = ("UID:sleep\nSUMMARY:Sleep\nDTSTART;TZID=America/New_York:20260601T200000\n"
             "DTEND;TZID=America/New_York:20260602T050000\nRRULE:FREQ=DAILY")
    past = "UID:p\nSUMMARY:Already over\nDTSTART;TZID=America/New_York:20260610T070000"
    ics.write_text(cal(WEEKLY, sleep, past, "UID:q\nSUMMARY:Dentist \"x\"\nDTSTART;TZID=America/New_York:20260611T130000"))
    (tmp_path / "urls").write_text(f"# comment\n\nfile://{ics}\n")
    up = gcal.upcoming()
    assert [o[3] for o in up] == ['Dentist "x"', "Standup"]           # no daily repeats, nothing finished
    for markup in (gcal.agenda(), gcal.month()):
        assert markup.count("(") == markup.count(")")
    assert "Dentist x" in gcal.agenda()                               # quotes stripped for yuck
    m = gcal.month()
    assert m.count('mc-dot c0') == 7      # 5 standups + dentist + the morning event; daily Sleep gets none


def test_no_feeds_shows_setup_hint(gcal):
    assert "not set up" in gcal.agenda()
