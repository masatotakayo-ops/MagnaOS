"""The screen law (aurora_slice/screens.py), one test per clause, over every screen."""
import os, tempfile
import pytest
from aurora_contracts import identity, permissions as perm
from aurora_slice import core, screens

def engine():
    return core.Slice(core.load_story(), tempfile.mkdtemp())

def lena():
    return perm.Principal("lena", "Member", desktops=frozenset({"plant"}))

def put(app, rel, text="x"):
    f = os.path.join(app.folder, "files", rel)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w") as out:
        out.write(text)

def ids(app, name, source=None, query=""):
    return [r["id"] for r in screens.read(name, app, "plant", query)["rows"] if source in (None, r["source"])]

def check(view):
    """Clause 1, usable on any screen read."""
    named = {s["name"]: s for s in view["sources"]}
    assert all(s["state"] in ("live", "partial", "standin", "off") for s in named.values())
    assert all(s["why"] for s in named.values() if s["state"] != "live")
    assert all(r["source"] in named and named[r["source"]]["state"] != "off" for r in view["rows"])

def test_an_empty_desktop_has_no_rows_and_every_gap_is_said():
    app = engine()
    for name in screens.SCREENS:
        view = screens.read(name, app, "plant")
        check(view)
        assert view["rows"] == [], name

def test_inbox_holds_are_decides_holds_and_leave_together():
    app = engine()
    app.ask(app.story["request"], lena())
    assert app.board.decide and ids(app, "inbox", "decide") == list(app.board.decide)
    check(screens.read("inbox", app, "plant"))
    held = list(app.board.decide)[0]
    app.approve(held, lena())
    assert held not in app.board.decide
    assert ids(app, "inbox", "decide") == list(app.board.decide)
    app.approve(list(app.board.decide)[0], lena())        # the send itself
    assert ids(app, "inbox", "decide") == []
    assert len(ids(app, "inbox", "buzz")) == len(app.buzz_mock.log) == 1

def test_calendar_shows_only_reported_joins():
    app = engine()
    app.ledger.emit("meeting.join", "planner", "plant", data={"id": "plant-standup", "name": "plant-standup", "plat": "livekit"}, ts=5.0)
    view = screens.read("calendar", app, "plant")
    check(view)
    assert [(r["title"], r["at"]) for r in view["rows"]] == [("plant-standup", 5.0)]

def test_a_read_writes_nothing():
    app = engine()
    app.ask(app.story["request"], lena())
    put(app, "line3/a.csv")
    before = (len(app.ledger.events), sorted(os.walk(app.folder)))
    for name in screens.SCREENS:
        screens.read(name, app, "plant")
    assert (len(app.ledger.events), sorted(os.walk(app.folder))) == before

def test_files_keeps_the_adapter_path_rule():
    app = engine()
    put(app, "line3/a.csv", "abc")
    put(app, "line3/.env", "secret")
    outside = tempfile.mkdtemp()
    open(os.path.join(outside, "other"), "w").close()
    os.symlink(outside, os.path.join(app.folder, "files", "line3", "way-out"))
    os.symlink("/nowhere/at/all", os.path.join(app.folder, "files", "line3", "dangling"))
    assert ids(app, "files") == ["line3"]
    assert ids(app, "files", query="path=line3") == ["line3/a.csv"]
    for bad in ("..", "line3/way-out", "line3/..%2F..", "line3/.env"):
        with pytest.raises(perm.Refused):
            screens.read("files", app, "plant", "path=" + bad)

def test_the_served_page_takes_the_three_windows():
    html = screens.page(b"<script>{\n}\n\n</script>")
    assert b"/screen/" in html and html.endswith(b"\n}\n\n</script>")
