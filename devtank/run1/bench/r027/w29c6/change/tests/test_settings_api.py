"""The Settings door: a row is offered only when something reads it, readers ask at the moment of use,
and one change is one entry in the workspace chain."""
import os, sys
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, desktops, model, settings_api as api, workspace
from aurora_slice.ledger import check_folder

ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant", "finance"}))
LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
NAMES = lambda: ["stand-in", "stand-in-b"]

def stack(data):
    top = workspace.Workspace(str(data))
    boards = desktops.Desktops(str(data), lambda d, s, f: core.Slice(s, f, holder=top.settings))
    return top, boards

def changed(folder):
    bad, entries = check_folder(str(folder))
    assert not bad, bad
    return [e["data"]["key"] for e in entries if e["type"] == "setting.changed"]

def set_all(top):
    for key, value in ((api.AIR, True), (api.MODEL, "stand-in-b"), (api.WORKER, "refuse-only")):
        assert api.change(top.settings, ADA, key, value, NAMES)["changed"]

def test_change_reaches_open_and_new_desktops_and_survives_restart(tmp_path):
    top, boards = stack(tmp_path)
    plant = boards.get("plant")[0]                     # open before the change
    assert not plant.airgapped() and plant.answer_mode() == "in-scope"
    set_all(top)
    for app in (plant, boards.get("finance")[0]):      # one already open, one opened after
        assert app.airgapped() and app.answer_mode() == "refuse-only"
    again, boards = stack(tmp_path)
    for d in ("plant", "finance"):
        app = boards.get(d)[0]
        assert app.airgapped() and app.answer_mode() == "refuse-only"
    assert api.stored(again.settings, api.MODEL) == "stand-in-b"

def test_one_change_one_entry_and_none_on_a_desktop(tmp_path):
    top, boards = stack(tmp_path)
    for d in ("plant", "finance"):
        boards.get(d)
    set_all(top)
    for key, value in ((api.AIR, True), (api.MODEL, "stand-in-b"), (api.WORKER, "refuse-only")):
        assert not api.change(top.settings, ADA, key, value, NAMES)["changed"]
    assert changed(tmp_path / workspace.FOLDER) == [api.AIR, api.MODEL, api.WORKER]
    assert changed(tmp_path / "plant") == changed(tmp_path / "finance") == []

def test_refusals_write_nothing(tmp_path):
    top, _ = stack(tmp_path)
    for who, key, value in ((LENA, api.AIR, True), (LENA, api.MODEL, "stand-in-b"), (ADA, api.MODEL, "nope"),
                            (ADA, "sys.magicdns", False), (ADA, api.AIR, "yes")):
        with pytest.raises(perm.Refused):
            api.change(top.settings, who, key, value, NAMES)
    assert changed(tmp_path / workspace.FOLDER) == []

def test_model_reads_the_holder_at_every_call(tmp_path, monkeypatch):
    top, _ = stack(tmp_path)
    monkeypatch.delenv("AURORA_MODEL", raising=False)
    monkeypatch.setattr(model, "chosen", lambda: api.stored(top.settings, api.MODEL))
    assert model.Model("http://x").name == "stand-in"
    api.change(top.settings, ADA, api.MODEL, "stand-in-b", NAMES)
    assert model.Model("http://x").name == "stand-in-b"
    api.change(top.settings, ADA, api.MODEL, "", NAMES)
    assert model.Model("http://x").name == "stand-in"

def test_view_offers_only_live_rows(tmp_path):
    top, _ = stack(tmp_path)
    got = api.view(top.settings, LENA, NAMES)
    assert [r["key"] for r in got["rows"]] == list(api.LIVE)
    assert {r["key"] for r in got["rows"] if r["may_change"]} == {api.WARN}
    assert got["not_connected"] == len(api.settings.CATALOG) - len(api.LIVE)

def test_the_staging_service_points_the_model_at_the_holder():
    text = open(os.path.join(os.path.dirname(__file__), "..", "deploy", "staging", "slice_service.py")).read()
    assert "model.chosen = lambda: settings_api.stored(top.settings, settings_api.MODEL)" in text

def test_the_screen_is_added_to_the_served_page():
    assert b"data-aset-key" in api.page(b"<script>{\nx\n}\n\n</script>")
