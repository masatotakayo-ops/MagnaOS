"""meeting.join is written only on LiveKit's own signed 'participant_joined', once per join."""
import base64, hashlib, json, time
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import meeting
from aurora_slice.ledger import WorkLedger, check_folder

SECRET = "s" * 32

def signed(event="participant_joined", identity="agent:plant:yield-analyst", room="plant-standup",
           secret=SECRET, ms="1000500", exp=60):
    body = json.dumps({"event": event, "room": {"name": room},
                       "participant": {"identity": identity, "joinedAtMs": ms}}).encode()
    auth = meeting.token("aurora", secret, {"nbf": int(time.time()), "exp": int(time.time()) + exp,
                                            "sha256": base64.b64encode(hashlib.sha256(body).digest()).decode()})
    return auth, body

def hook(auth, body):
    return meeting.hook("aurora", SECRET, auth, body)

def test_a_signed_join_names_desktop_agent_room_and_time():
    assert hook(*signed()) == ("plant", "yield-analyst", "plant-standup", 1000.5)

@pytest.mark.parametrize("bad", ["secret", "body", "expired", "empty"])
def test_what_livekit_did_not_sign_is_refused(bad):
    auth, body = signed(secret="x" * 32) if bad == "secret" else signed(exp=-5) if bad == "expired" else signed()
    with pytest.raises(perm.Refused):
        hook("" if bad == "empty" else auth, body + b" " if bad == "body" else body)

@pytest.mark.parametrize("change", [{"event": "participant_connection_aborted"}, {"event": "participant_left"},
                                    {"identity": "lena"}, {"room": "finance-close"}])
def test_only_an_agent_joining_its_own_desktop_counts(change):
    assert hook(*signed(**change)) is None

def test_one_entry_per_join_also_after_a_restart(tmp_path):
    one = ("plant", "yield-analyst", "plant-standup", 1000.5)
    led = WorkLedger(str(tmp_path))
    assert meeting.joined(led, *one) and not meeting.joined(led, *one)
    led = WorkLedger(str(tmp_path))
    assert not meeting.joined(led, *one)
    assert meeting.joined(led, *one[:3], 2000.0)                      # a rejoin is a new join
    assert [e["type"] for e in led.feed()] == ["meeting.join"] * 2
    assert check_folder(str(tmp_path))[0] == []
