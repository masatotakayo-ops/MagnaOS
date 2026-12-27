"""In the slice container (smoke.sh): a token and a signal socket are not a join, and only LiveKit
may post to the join door. The positive half needs a media client: deploy/join_live.py."""
import time, urllib.error, urllib.request
from live_check import S, call, check, join, need, state

def joins():
    return [e for e in state("plant")["events"] if e["type"] == "meeting.join"]

def signal_only():
    before = joins()
    code, out = call("/meeting/token", "lena", {"room": "plant-signal-%d" % time.time(), "desktop": "plant"})
    need(code == 200 and join(out["token"])[0] == 101, (code, out))
    time.sleep(3)
    need(joins() == before, joins())
    return "token issued and socket open, meeting.join count stays %d" % len(before)

def unsigned():
    before = joins()
    req = urllib.request.Request(S + "/meeting/hook", b'{"event":"participant_joined"}', {"Authorization": "x"})
    try:
        code = urllib.request.urlopen(req, timeout=10).status
    except urllib.error.HTTPError as e:
        code = e.code
    need(code == 401 and joins() == before, code)
    return "401, nothing written"

check("meeting: a token and a signal socket are not a join", signal_only)
check("meeting: an unsigned join report is refused", unsigned)
print("PROBE-END")
