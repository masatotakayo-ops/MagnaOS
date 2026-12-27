"""One value, one store: the wizard's model and the Settings model are the same value, read at use."""
from aurora_contracts import permissions as perm
from aurora_slice import first_run, model, settings_api, workspace
from test_setup import CODE, Kc, ask

def test_settings_change_outlives_the_wizard_choice(tmp_path, monkeypatch):
    offered = lambda: ["m1", "m2"]
    top = workspace.Workspace(str(tmp_path))
    first_run.FirstRun(top, Kc(), CODE, offered).run(ask(model="m1"))
    monkeypatch.setattr(model, "chosen", lambda: settings_api.stored(top.settings, settings_api.MODEL))
    assert model.Model().name == "m1"                      # the wizard's choice is in force
    owner = perm.Principal("id-omar", "Owner")
    settings_api.change(top.settings, owner, "sys.model", "m2", offered)
    again = workspace.Workspace(str(tmp_path))             # restart
    run = first_run.FirstRun(again, Kc(), CODE, offered)
    monkeypatch.setattr(model, "chosen", lambda: settings_api.stored(again.settings, settings_api.MODEL))
    assert model.Model().name == "m2" and "model" not in run.record
