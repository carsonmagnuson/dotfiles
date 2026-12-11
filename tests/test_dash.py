"""Habit tracking writes into real Obsidian daily notes (eww/scripts/dash.py): it must never mangle them."""
import datetime as dt

import pytest

from conftest import REPO, load_script

DAY = dt.date(2026, 6, 10)


@pytest.fixture
def dash(tmp_path, monkeypatch):
    monkeypatch.setenv("VAULT", str(tmp_path / "vault"))
    d = load_script(REPO / "eww/.config/eww/scripts/dash.py", "dash")
    monkeypatch.setattr(d, "TODAY", DAY)
    monkeypatch.setattr(d, "DATA", str(tmp_path / "habits.json"))
    return d


def write(d, text):
    p = d.note(DAY)
    import os
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)
    return p


def test_creates_note_and_block(dash):
    dash.set_prop(DAY, "meditation", "true")
    assert open(dash.note(DAY)).read() == "---\nmeditation: true\n---\n"
    assert dash.props(DAY) == {"meditation": "true"}


def test_adds_to_existing_block_and_keeps_body(dash):
    p = write(dash, "---\ntags:\n  - daily\nmood: ok\n---\n# Today\n\nwent well\n")
    dash.set_prop(DAY, "meditation", "true")
    assert open(p).read() == "---\ntags:\n  - daily\nmood: ok\nmeditation: true\n---\n# Today\n\nwent well\n"


def test_updates_in_place(dash):
    p = write(dash, "---\nmeditation: false\nsleep: 6\n---\nbody\n")
    dash.set_prop(DAY, "meditation", "true")
    assert open(p).read() == "---\nmeditation: true\nsleep: 6\n---\nbody\n"


def test_dashes_inside_a_value_or_body_dont_end_the_block(dash):
    # the old pattern ended the block at "wait---" and mangled the note
    p = write(dash, "---\nsummary: wait---\ntitle: a---b\n---\ntext\n\n---\n\nmore text after a rule\n")
    dash.set_prop(DAY, "meditation", "true")
    assert open(p).read() == ("---\nsummary: wait---\ntitle: a---b\nmeditation: true\n---\n"
                              "text\n\n---\n\nmore text after a rule\n")
    assert dash.props(DAY) == {"summary": "wait---", "title": "a---b", "meditation": "true"}


def test_note_starting_with_a_rule_but_no_block(dash):
    p = write(dash, "some text\n---\nnot: properties\n---\n")
    assert dash.props(DAY) == {}
    dash.set_prop(DAY, "meditation", "true")
    assert open(p).read() == "---\nmeditation: true\n---\nsome text\n---\nnot: properties\n---\n"


def test_empty_block_and_crlf(dash):
    write(dash, "---\n---\nbody\n")
    dash.set_prop(DAY, "a", "1")
    assert open(dash.note(DAY)).read() == "---\na: 1\n---\nbody\n"
    p = write(dash, "---\r\nb: 2\r\n---\r\nbody\r\n")     # old code added a second block on top
    assert dash.props(DAY) == {"b": "2"}
    dash.set_prop(DAY, "a", "1")
    assert open(p).read().count("---") == 2


def test_toggle_and_streak(dash, monkeypatch):
    import json, sys
    json.dump({"habits": ["Meditation"]}, open(dash.DATA, "w"))
    for back in (1, 2):
        dash.set_prop(DAY - dt.timedelta(days=back), "meditation", "true")
    monkeypatch.setattr(sys, "argv", ["dash.py", "toggle", "Meditation"])
    dash.main()
    assert dash.props(DAY)["meditation"] == "true"
    assert dash.streak(set(dash.load()["done"]["Meditation"])) == 3
    dash.main()                                          # toggling again un-ticks today
    assert dash.props(DAY)["meditation"] == "false"


def test_sleep_sync(dash, tmp_path):
    import os
    os.makedirs(os.path.dirname(dash.note(DAY)))
    os.makedirs(os.path.dirname(dash.SLEEP_LOG))
    open(dash.SLEEP_LOG, "w").write("# log\n- 2026-06-09, 7.43\n2026-05-01, 8\ngarbage\n")
    dash.sync_sleep()
    assert dash.props(DAY - dt.timedelta(days=1)) == {"sleep": "7.4"}
    assert not os.path.exists(dash.note(dt.date(2026, 5, 1)))          # older than 2 weeks: left alone
