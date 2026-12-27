"""Inbox, Calendar, and Files behind their doors."""
import json, os, threading
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, desktops, places, server

def person(sub, role="Member", desks=("plant",)):
    return perm.Principal(sub, role, desktops=frozenset(desks))

LENA, OMAR, VERA = person("lena"), person("omar"), person("vera", "Viewer")

@pytest.fixture
def box(tmp_path):
    app = core.Slice(desktops.story_for("plant"), str(tmp_path / "plant"))
    return app, threading.RLock(), str(tmp_path)

def drop(data, sub, name, value):
    os.makedirs(places.person_dir(data, sub), exist_ok=True)
    with open(os.path.join(places.person_dir(data, sub), name), "w") as f:
        f.write(value if isinstance(value, str) else json.dumps(value))

def cal(name, desks, start="2026-12-28T10:00:00+00:00", end="2026-12-28T11:00:00+00:00"):
    return {"name": name, "desktops": desks, "events": [{"title": "Salary talk", "start": start, "end": end}]}

def at(hhmm):
    return places._when("2026-12-28T%s:00+00:00" % hhmm)

MAIL = [{"source": "outlook", "from": "a@x.test", "subject": "Hi", "body": "Can you ship?", "at": "2026-12-27T08:00:00+00:00"}]

def test_empty_until_a_connector_gives_something(box):
    app, lock, data = box
    got = places.inbox(app, lock, LENA, "plant", data)
    assert got["items"] == [] and [s["state"] for s in got["sources"]][2:] == ["not connected"] * 2
    assert places.calendar(app, lock, LENA, "plant", data)["events"] == []

def test_mail_is_the_persons_own(box):
    app, lock, data = box
    drop(data, "omar", "mail.json", MAIL)
    assert places.inbox(app, lock, LENA, "plant", data)["items"] == []
    mine = places.inbox(app, lock, OMAR, "plant", data)["items"]
    assert [(m["subject"], m["standin"], m["why"]) for m in mine] == [("Hi", True, "Question")]

@pytest.mark.parametrize("bad", ["{", '{"a": 1}', '[{"from": "x"}]'])
def test_a_bad_connector_file_is_named_not_shown(box, bad):
    app, lock, data = box
    drop(data, "lena", "mail.json", bad)
    got = places.inbox(app, lock, LENA, "plant", data)
    assert got["items"] == [] and got["sources"][2]["state"].startswith("the connector file")

def test_others_are_only_busy_and_only_on_their_desktops(box):
    app, lock, data = box
    drop(data, "omar", "calendar.json", cal("Omar", ["plant"]))
    drop(data, "pia", "calendar.json", cal("Pia", ["finance"]))
    got = places.calendar(app, lock, LENA, "plant", data)
    assert "Salary" not in json.dumps(got) and [e["title"] for e in got["events"]] == ["Busy"]
    assert "Pia" not in json.dumps(got)

def test_find_skips_busy_and_book_refuses_a_clash(box):
    app, lock, data = box
    drop(data, "omar", "calendar.json", cal("Omar", ["plant"]))
    omar = os.path.basename(places.person_dir(data, "omar"))
    ask = {"people": [omar], "start": at("09:00"), "end": at("12:00"), "minutes": 60}
    assert [s["start"] for s in places.find(data, LENA, "plant", ask)["slots"]] == [at("09:00"), at("11:00")]
    with pytest.raises(perm.Refused):
        places.book(app, lock, LENA, "plant", data, {"title": "x", "people": [omar], "start": at("10:30"), "end": at("11:30")})
    assert places.booked(data, "plant") == []
    places.book(app, lock, LENA, "plant", data, {"title": "Sync", "people": [omar], "start": at("11:00"), "end": at("12:00")})
    assert [s["start"] for s in places.find(data, LENA, "plant", ask)["slots"]] == [at("09:00")]
    last = app.ledger.events[-1]
    assert (last["type"], last["actor"], last["data"]["act"]) == ("admin.action", "lena", "book") and app.ledger.check()

def test_an_unreadable_calendar_is_not_free_time(box):
    app, lock, data = box
    drop(data, "omar", "calendar.json", "{")
    with pytest.raises(perm.Refused):
        places.find(data, LENA, "plant", {"people": [], "start": at("09:00"), "end": at("12:00"), "minutes": 30})

def test_viewer_cannot_book_or_save(box):
    app, lock, data = box
    with pytest.raises(perm.Refused):
        places.book(app, lock, VERA, "plant", data, {"title": "x", "people": [], "start": at("09:00"), "end": at("10:00")})
    with pytest.raises(perm.Refused):
        places.save(app, lock, VERA, "plant", data, {"project": "home", "path": "a.txt", "content": "x"})
    assert places.booked(data, "plant") == [] and places.files(app, lock, VERA, "plant", data, {})["entries"] == []

def test_save_list_read_and_stay_inside(box, tmp_path_factory):
    app, lock, data = box
    places.save(app, lock, LENA, "plant", data, {"project": "home", "path": "notes/a.txt", "content": "hello"})
    got = places.files(app, lock, LENA, "plant", data, {"path": ["notes"]})
    assert [(e["name"], e["size"]) for e in got["entries"]] == [("a.txt", 5)]
    assert places.files(app, lock, LENA, "plant", data, {"path": ["notes/a.txt"]})["text"] == "hello"
    outside = tmp_path_factory.mktemp("outside")
    (outside / "secret").write_text("zq7secret")
    home = os.path.join(places.projects_dir(data, "plant"), "home")
    os.symlink(outside / "secret", os.path.join(home, "out"))
    os.symlink(outside / "new", os.path.join(home, "dangling"))
    top = places.files(app, lock, LENA, "plant", data, {})
    assert top["blocked"] == 2 and [e["name"] for e in top["entries"]] == ["notes"]
    for rel in ("out", "../x", ".ssh/key", "/etc/passwd"):
        with pytest.raises(perm.Refused):
            places.files(app, lock, LENA, "plant", data, {"path": [rel]})
    with pytest.raises(perm.Refused):
        places.save(app, lock, LENA, "plant", data, {"project": "home", "path": "dangling", "content": "x"})
    assert not (outside / "new").exists()
    with pytest.raises(perm.Refused):
        places.files(app, lock, LENA, "plant", data, {"project": ["../.."]})
    with pytest.raises(perm.Refused):
        places.save(app, lock, LENA, "plant", data, {"project": "nope", "path": "a", "content": "x"})

def test_the_windows_are_added_to_the_served_page(box):
    html = places.page(server.page(os.path.join(server.HERE, "mockup.html")))
    assert b"data-pl=" in html
