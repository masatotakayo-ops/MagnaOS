"""One workspace history over one chain per desktop (aurora_slice/workspace.py)."""
import json, os, shutil, sys, threading
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from aurora_contracts import permissions as perm
from aurora_slice import core, desktops, workspace
from aurora_slice.ledger import check_folder

ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant", "finance"}))
LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
AIR = "turn on air-gapped mode"

def stack(data):
    top = workspace.Workspace(str(data))
    def make(d, story, folder):
        top.admit(d)
        return core.Slice(story, folder, holder=top.settings)
    return top, desktops.Desktops(str(data), make)

def open_(top, boards, *names):
    apps = [boards.get(n)[0] for n in names]
    for n, a in zip(names, apps):
        top.anchor(n, a.ledger)
    return apps

def grow(top, app, name, p=ADA):
    app.say("worker requests refuse only", p)
    app.ledger.emit("admin.action", p.id, name, data={"cat": "test", "act": "grew", "obj": name})
    top.anchor(name, app.ledger)

def test_a_workspace_setting_set_on_one_desktop_is_in_force_on_all(tmp_path):
    top, boards = stack(tmp_path)
    plant, finance = open_(top, boards, "plant", "finance")
    plant.say(AIR, ADA)
    assert finance.airgapped() and finance.answer_mode() == plant.answer_mode()
    assert [e["type"] for e in top.ledger.feed()] == ["setting.changed"]
    assert "setting.changed" not in [e["type"] for e in plant.ledger.feed()]

def test_a_member_cannot_change_it_from_any_desktop(tmp_path):
    top, boards = stack(tmp_path)
    plant, finance = open_(top, boards, "plant", "finance")
    with pytest.raises(perm.Refused):
        plant.say(AIR, LENA)
    assert not finance.airgapped() and not top.ledger.feed()

def test_the_setting_is_restored_from_the_workspace_chain(tmp_path):
    top, boards = stack(tmp_path)
    open_(top, boards, "plant")[0].say(AIR, ADA)
    top, boards = stack(tmp_path)
    assert open_(top, boards, "finance")[0].airgapped()
    assert top.settings.history and top.ledger.check()

def test_a_copy_of_a_setting_in_a_desktop_ledger_does_not_win(tmp_path):
    alone = core.Slice(desktops.story_for("plant"), str(tmp_path / "plant"))     # before the holder
    alone.say(AIR, ADA)
    top, boards = stack(tmp_path)
    assert not open_(top, boards, "plant")[0].airgapped()       # a stated limit: set it again after upgrading

@pytest.mark.parametrize("harm,why", [("older", "has "), ("deleted", "has 0 entries")])
def test_an_older_or_deleted_desktop_is_refused(tmp_path, harm, why):
    top, boards = stack(tmp_path)
    plant, finance = open_(top, boards, "plant", "finance")
    shutil.copytree(tmp_path / "finance", tmp_path / "_old")
    grow(top, finance, "finance")
    shutil.rmtree(tmp_path / "finance")
    if harm == "older":
        shutil.copytree(tmp_path / "_old", tmp_path / "finance")
        assert not check_folder(str(tmp_path / "finance"))[0]     # alone, the old copy still verifies
    assert any(why in p for p in workspace.problems(str(tmp_path)))
    top, boards = stack(tmp_path)
    with pytest.raises(workspace.Broken, match=why):
        boards.get("finance")
    assert boards.get("plant") and "finance" not in boards.apps

def test_a_history_rewritten_with_the_desktops_own_key_is_refused(tmp_path):
    top, boards = stack(tmp_path)
    plant, = open_(top, boards, "plant")
    shutil.copytree(tmp_path / "plant", tmp_path / "_fork")
    grow(top, plant, "plant")
    other = core.Slice(desktops.story_for("plant"), str(tmp_path / "_fork"), holder=top.settings)
    for i in range(40):
        other.ledger.emit("admin.action", "mallory", "plant", data={"cat": "test", "act": "other", "obj": str(i)})
    shutil.rmtree(tmp_path / "plant")
    shutil.move(tmp_path / "_fork", tmp_path / "plant")
    assert not check_folder(str(tmp_path / "plant"))[0]
    assert any("is not the one" in p for p in workspace.problems(str(tmp_path)))

def test_entries_written_after_the_last_anchor_are_allowed_and_not_yet_covered(tmp_path):
    top, boards = stack(tmp_path)
    plant, = open_(top, boards, "plant")
    shutil.copytree(tmp_path / "plant", tmp_path / "_old")
    plant.ledger.emit("admin.action", "ada", "plant", data={"cat": "test", "act": "grew", "obj": "x"})
    assert workspace.problems(str(tmp_path)) == []               # a kill before the anchor is not an alarm
    shutil.rmtree(tmp_path / "plant")
    shutil.copytree(tmp_path / "_old", tmp_path / "plant")
    assert workspace.problems(str(tmp_path)) == []               # the window: only up to the last anchor

def test_putting_back_both_chains_together_needs_an_outside_anchor(tmp_path):
    data = tmp_path / "data"
    top, boards = stack(data)
    plant, = open_(top, boards, "plant")
    shutil.copytree(data, tmp_path / "old")
    grow(top, plant, "plant")
    seen = top.ledger.head()
    shutil.rmtree(data)
    shutil.copytree(tmp_path / "old", data)
    assert workspace.problems(str(data)) == [] and stack(data)[0].ledger.head() != seen

def test_a_changed_workspace_chain_stops_the_start(tmp_path):
    top, boards = stack(tmp_path)
    open_(top, boards, "plant")[0].say(AIR, ADA)
    path = tmp_path / "_workspace" / "ledger.jsonl"
    path.write_text(path.read_text().replace("true", "false", 1))
    assert workspace.problems(str(tmp_path))
    with pytest.raises(Exception, match="does not verify"):
        workspace.Workspace(str(tmp_path))

def test_two_desktops_reading_and_setting_at_once_do_not_deadlock(tmp_path):
    top, boards = stack(tmp_path)
    apps = open_(top, boards, "plant", "finance")
    def work(name, app):
        for _ in range(8):
            with boards.locks[name]:
                grow(top, app, name)
                app.say("worker requests in scope", ADA)
    ts = [threading.Thread(target=work, args=(n, a), daemon=True) for n, a in zip(("plant", "finance"), apps)]
    [t.start() for t in ts]
    [t.join(120) for t in ts]
    assert not any(t.is_alive() for t in ts)
    assert workspace.problems(str(tmp_path)) == [] and top.ledger.check()
