"""Arabic at the display, and who is offered an approve control. No browser here: deploy checks do that."""
import json, os, re

from aurora_contracts import permissions as perm
from aurora_slice import board, brand
from aurora_slice.core import Slice, load_story

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "aurora_slice")
JS = open(os.path.join(SRC, "arabic.js"), encoding="utf-8").read()


def person(name, role="Member"):
    return perm.Principal(name, role, desktops=frozenset({"plant"}))


def held(tmp_path):
    story = load_story()
    app = Slice(story, str(tmp_path))
    app.say(story["request"], person("lena"))
    return app


def flags(app, p):
    return [(d["may_approve"], d["may_refuse"]) for d in board.board(app, person=p)["decide"]]


def test_board_offers_approve_only_to_who_may_approve(tmp_path):
    app = held(tmp_path)
    assert flags(app, person("lena")) == [(True, True)]          # her own start
    assert flags(app, person("ada", "Admin")) == [(True, True)]
    assert flags(app, person("mo")) == [(False, False)]          # another member
    assert flags(app, person("vic", "Viewer")) == [(False, False)]
    assert flags(app, None) == [(False, False)]                  # nobody named: nothing offered


def test_every_event_type_has_an_arabic_name():
    path = os.path.join(SRC, "..", "aurora_contracts", "data", "events.json")
    with open(path) as f:
        missing = [t for t in json.load(f) if "'%s':'" % t not in JS]
    assert not missing


def test_arabic_copy_keeps_the_brand_rules():
    words = [w for w in re.findall(r"'((?:[^'\\\n]|\\.)*)'", JS) if re.search("[\u0600-\u06ff]", w)]
    assert len(words) > 150
    assert not [w for w in words if "\u2014" in w or "/" in w]


def test_arabic_letters_have_a_served_face():
    style = brand.style().decode()
    for family, weight in (("Inter", 500), ("Inter", 600), ("DM Mono", 400)):
        assert re.search(r"font-family:'%s';font-style:normal;font-weight:%d;[^}]*DejaVu[^}]*U\+0600" % (family, weight),
                         style), (family, weight)
    for name in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):
        assert brand.font("/fonts/" + name)[0][:4] == b"\x00\x01\x00\x00"


def test_windows_with_no_service_show_no_sample_and_are_translated():
    screen = open(os.path.join(SRC, "places_screen.js"), encoding="utf-8").read()
    said = re.findall(r"(?:wall|flows|evolve):\['([^']+)',\s*'([^']+)'\]", screen)
    assert len(said) == 3
    assert not [w for pair in said for w in pair if "'%s':'" % w not in JS]
    for words in ("Search is not connected", "Sealed containers for projects are not connected yet."):
        assert words in screen and "'%s':'" % words in JS
