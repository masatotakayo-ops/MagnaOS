"""Buzz goes away around a held send: held again, nothing lost, sent exactly once."""
import pytest
from aurora_slice import core, mocks
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

def held_send(folder):
    s = core.Slice(core.load_story(), str(folder))
    me = person(s.story)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    return s, me

def only_item(s):
    assert s.jobs["J1"].state == "held" and len(s.board.decide) == 1
    return next(iter(s.board.decide.values()))

def done_once(s):
    assert s.jobs["J1"].state == "done" and len(s.buzz_mock.log) == 1 and not s.board.decide
    assert check_folder(s.folder, state=True)[0] == []

def test_buzz_down_holds_the_send_again_and_it_goes_out_once(tmp_path):
    s, me = held_send(tmp_path)
    s.buzz_mock.down = True
    for _ in range(2):
        with pytest.raises(ConnectionError):
            s.say("approve the send", me)
        assert "Buzz did not answer" in only_item(s)["title"] and s.buzz_mock.log == []
    s.buzz_mock.down = False
    s.say("approve the send", me)
    done_once(s)

@pytest.mark.parametrize("lose", ["reply to the post", "everything after the post"])
def test_a_lost_reply_never_posts_twice(tmp_path, lose):
    s, me = held_send(tmp_path)
    real, armed = s.buzz_mock.as_signer, [True]
    def flaky(name):
        transport = real(name)
        def t(req):
            if armed and s.buzz_mock.log and lose != "reply to the post":
                raise ConnectionError("away")
            out = transport(req)
            if armed and "query" not in req and lose == "reply to the post":
                armed.clear()
                raise ConnectionError("lost")
            return out
        return t
    s.buzz_mock.as_signer = flaky
    with pytest.raises(ConnectionError):
        s.say("approve the send", me)
    assert len(s.buzz_mock.log) == 1 and "Buzz did not answer" in only_item(s)["title"]
    armed.clear()
    s = core.Slice(core.load_story(), str(tmp_path))      # what was there before the first try survives
    s.say("approve the send", me)
    done_once(s)

def test_one_lost_read_back_is_read_again_and_the_job_is_done(tmp_path):
    s, me = held_send(tmp_path)
    real, armed = s._read_back, [True]
    def once(job):
        if armed:
            armed.clear()
            raise ConnectionError("lost")
        return real(job)
    s._read_back = once
    s.say("approve the send", me)
    done_once(s)

class Kill(BaseException):
    pass

def test_a_restart_during_the_outage_starts_and_holds_the_send(tmp_path, monkeypatch):
    s, me = held_send(tmp_path)
    def die(req):
        raise Kill
    s.buzz_mock.as_signer = lambda name: die          # killed after the yes, before the send
    with pytest.raises(BaseException):
        s.say("approve the send", me)

    class Away(mocks.MockBuzz):
        def __init__(self):
            super().__init__()
            self.down = True
    real = mocks.MockBuzz
    monkeypatch.setattr(mocks, "MockBuzz", Away)
    s = core.Slice(core.load_story(), str(tmp_path))
    only_item(s)
    s.buzz_mock.down = False
    s.say("approve the send", me)
    monkeypatch.setattr(mocks, "MockBuzz", real)
    done_once(s)
