"""Who may release a held item, at the engine, with no Docker. The live form is deploy/staging/role_check.py."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core

PLANT = frozenset({"plant"})
NO = [perm.Principal("mara", "Member", desktops=PLANT), perm.Principal("vic", "Viewer", desktops=PLANT),
      perm.Principal("ina", "Admin", desktops=frozenset({"finance"}))]
LENA = perm.Principal("lena", "Member", desktops=PLANT)
PAUL = perm.Principal("paul", "Admin", desktops=PLANT)

@pytest.mark.parametrize("plan", [("approve", "approve"), ("deny",), ("approve", "deny")])
def test_only_the_asker_or_the_desktop_admin_releases(tmp_path, plan):
    app = core.Slice(core.load_story(), str(tmp_path))
    job = app.ask(app.story["request"], LENA)
    for decision in plan:
        item, = app.board.decide
        kind = app.board.decide[item]["kind"]
        before = (list(app.board.decide), job.state, len(app.buzz_mock.log), len(app.ledger.events))
        for p in NO:
            for act in (lambda: app.approve(item, p), lambda: app.deny(item, p),
                        lambda: app.say("approve the " + kind, p), lambda: app.say("deny", p)):
                with pytest.raises(perm.Refused):
                    act()
                assert before == (list(app.board.decide), job.state, len(app.buzz_mock.log), len(app.ledger.events))
        getattr(app, decision)(item, PAUL)
        assert item not in app.board.decide
    assert job.state == ("done" if plan == ("approve", "approve") else "cancelled")
