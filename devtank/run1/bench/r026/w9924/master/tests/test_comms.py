"""Inbox, Calendar, and Files: a yes and a no both change what happens downstream."""
import base64, os
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import comms, core, desktops

LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
VERA = perm.Principal("vera", "Viewer", desktops=frozenset({"plant"}))
PETE = perm.Principal("pete", "Member", desktops=frozenset({"finance"}))

@pytest.fixture
def app(tmp_path):
    return core.Slice(desktops.story_for("plant"), str(tmp_path / "plant"))

def do(app, p, what, **a):
    return comms.change(app, p, "plant", what, a)

def see(app, what, p=LENA, **q):
    return comms.read(app, p, "plant", what, {k: [v] for k, v in q.items()})

def b64(s):
    return base64.b64encode(s.encode()).decode()

def test_new_desktop_is_empty(app):
    assert see(app, "inbox")["mail"] == [] and see(app, "calendar")["events"] == [] and see(app, "files")["entries"] == []

@pytest.mark.parametrize("yes,sent", [(True, 1), (False, 0)])
def test_reply_waits_for_a_yes(app, yes, sent):
    mid = comms.deliver(app, "Stand-in mail", "Kit", "kit@supplier.test", "Order", "Where is it?")
    held = do(app, LENA, "reply", id=mid, text="On its way")["held"]
    assert see(app, "inbox")["sent"] == [] and app.mail_out == []
    assert do(app, LENA, "reply", id=mid, text="On its way")["held"] == held      # asked twice, held once
    (app.approve if yes else app.deny)(held, LENA)
    assert len(see(app, "inbox")["sent"]) == sent and len(app.mail_out) == sent and held not in app.board.decide

@pytest.mark.parametrize("yes,left", [(True, 0), (False, 1)])
def test_event_and_file_removal_wait_for_a_yes(app, yes, left):
    do(app, LENA, "event", title="Heater swap", start="2026-12-28T06:00", end="2026-12-28T10:00")
    do(app, LENA, "mkdir", path="reports")
    do(app, LENA, "write", path="reports/a.txt", data=b64("yield 97"))
    assert see(app, "file", path="reports/a.txt")["text"] == "yield 97"
    one = do(app, LENA, "event/remove", id="e1")["held"]
    two = do(app, LENA, "remove", path="reports/a.txt")["held"]
    for i in (one, two):
        (app.approve if yes else app.deny)(i, LENA)
    assert len(see(app, "calendar")["events"]) == left and len(see(app, "files", path="reports")["entries"]) == left

def test_a_file_changed_after_the_hold_is_not_deleted(app):
    do(app, LENA, "write", path="a.txt", data=b64("one"))
    held = do(app, LENA, "remove", path="a.txt")["held"]
    do(app, LENA, "write", path="a.txt", data=b64("two"))
    app.approve(held, LENA)
    assert see(app, "file", path="a.txt")["text"] == "two"

def test_restart_keeps_holds_events_files_and_mail(tmp_path):
    story = desktops.story_for("plant")
    app = core.Slice(story, str(tmp_path / "plant"))
    mid = comms.deliver(app, "Stand-in mail", "Kit", "kit@supplier.test", "Order", "Where is it?")
    do(app, LENA, "event", title="Swap", start="2026-12-28T06:00", end="2026-12-28T10:00")
    do(app, LENA, "write", path="a.txt", data=b64("one"))
    held = do(app, LENA, "reply", id=mid, text="On its way")["held"]
    again = core.Slice(story, str(tmp_path / "plant"))
    assert [e["title"] for e in see(again, "calendar")["events"]] == ["Swap"]
    assert see(again, "file", path="a.txt")["text"] == "one"
    again.approve(held, LENA)
    assert [s["body"] for s in see(again, "inbox")["sent"]] == ["On its way"]

@pytest.mark.parametrize("path", ["../x", "/etc/passwd", ".ssh/key", "~/x", "link/x", "dangling"])
def test_a_path_never_leaves_the_folder(app, tmp_path, path):
    root = comms.files_root(app)
    os.symlink(tmp_path, os.path.join(root, "link"))
    os.symlink(str(tmp_path / "x"), os.path.join(root, "dangling"))
    with pytest.raises(perm.Refused):
        do(app, LENA, "write", path=path, data=b64("x"))
    assert not (tmp_path / "x").exists()

def test_viewer_and_outsider_change_nothing(app):
    for p in (VERA, PETE):
        with pytest.raises(perm.Refused):
            do(app, p, "event", title="x", start="2026-12-28T06:00", end="2026-12-28T10:00")
    with pytest.raises(perm.Refused):
        see(app, "inbox", p=PETE)
    assert see(app, "calendar", p=VERA)["events"] == []
