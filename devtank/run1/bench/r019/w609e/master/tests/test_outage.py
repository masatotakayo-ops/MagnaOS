"""Buzz down at a send: held again, nothing lost, sent exactly once. No Docker.
Live form: deploy/outage_check.sh."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core

LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))

class Outage:
    """Breaks the mock relay: 'down' refuses every call, 'ack' stores the message and loses the answer,
    'after' stores and answers, then refuses the next read."""
    def __init__(self, app):
        self.mode, real = None, app.buzz_mock.as_signer
        def as_signer(who):
            send = real(who)
            def transport(req):
                if self.mode == "down":
                    raise ConnectionError("down")
                out = send(req)
                if "query" not in req and req.get("kind") == 9 and self.mode in ("ack", "after"):
                    lost, self.mode = self.mode, "down"
                    if lost == "ack":
                        raise TimeoutError("answer lost")       # not a ConnectionError, on purpose
                return out
            return transport
        app.buzz_mock.as_signer = as_signer

def send_item(tmp_path):
    app = core.Slice(core.load_story(), str(tmp_path))
    job = app.ask(app.story["request"], LENA)
    app.approve(next(iter(app.board.decide)), LENA)          # start
    assert job.state == "held"
    return app, job, Outage(app)

@pytest.mark.parametrize("mode, arrived", [("down", 0), ("ack", 1), ("after", 1)])
def test_an_outage_holds_the_send_and_it_goes_once(tmp_path, mode, arrived):
    app, job, buzz = send_item(tmp_path)
    buzz.mode = mode
    first, = app.board.decide
    with pytest.raises(ConnectionError):
        app.approve(first, LENA)
    second, = app.board.decide
    assert second != first and job.state == "held" and len(app.buzz_mock.log) == arrived
    buzz.mode = "down"                                        # a second yes while still down
    with pytest.raises(ConnectionError):
        app.approve(second, LENA)
    third, = app.board.decide
    assert job.state == "held" and len(app.buzz_mock.log) == arrived
    buzz.mode = None
    app.approve(third, LENA)
    assert job.state == "done" and len(app.buzz_mock.log) == 1 and not app.board.decide and app.ledger.check()

def test_a_process_that_dies_mid_send_starts_again_with_buzz_down(tmp_path, monkeypatch):
    app, job, buzz = send_item(tmp_path)
    class Died(BaseException):
        pass
    def die(*a, **k):
        raise Died
    app.verify = die                                          # killed after the post, before the check
    with pytest.raises(Died):
        app.approve(next(iter(app.board.decide)), LENA)
    class Down(core.mocks.MockBuzz):
        def as_signer(self, who):
            def transport(req):
                raise ConnectionError("down")
            return transport
    real = core.mocks.MockBuzz
    monkeypatch.setattr(core.mocks, "MockBuzz", Down)
    app = core.Slice(core.load_story(), str(tmp_path))        # must start, not crash
    print(app.jobs["J1"].state, app.board.decide)
    assert app.ledger.check() and len(real().log) == 0
