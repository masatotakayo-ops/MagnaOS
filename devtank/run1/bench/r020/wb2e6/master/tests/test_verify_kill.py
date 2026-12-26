"""The process dies after the send is submitted and before the read-back, and Buzz is away at the next
start. The stand-in Buzz here fails reads too: a real stopped relay answers nothing."""
import os, pytest
from aurora_slice import core, mocks
from aurora_slice.__main__ import person

class Relay(mocks.MockBuzz):
    away = False
    def as_signer(self, who):
        send = super().as_signer(who)
        def transport(req):
            if Relay.away:
                raise ConnectionError("Buzz is away")
            return send(req)
        return transport

def test_kill_before_read_back_then_relay_away(tmp_path, monkeypatch):
    monkeypatch.setattr(mocks, "MockBuzz", Relay)
    story, folder = core.load_story(), str(tmp_path / "plant")
    me = person(story)
    pid = os.fork()
    if pid == 0:
        app = core.Slice(story, folder)
        app.ask(story["request"], me)
        app.approve(next(iter(app.board.decide)), me)
        core.Slice.verify = lambda *a: os._exit(9)
        app.approve(next(iter(app.board.decide)), me)
        os._exit(1)
    assert os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == 9
    Relay.away = True
    for _ in range(2):                       # two visits while away: each refused, nothing forgotten
        with pytest.raises(OSError):
            core.Slice(story, folder)
    Relay.away = False
    app = core.Slice(story, folder)
    assert [j.state for j in app.jobs.values()] == ["done"]
    assert len(app.buzz_mock.log) == 1 and not app.board.decide and not app.doing and app.ledger.check()
