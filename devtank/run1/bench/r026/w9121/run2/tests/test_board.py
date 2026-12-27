"""GET /board: what Work, Decide, and Ledger show comes from the engine, and only to a signed-in caller."""
import json, threading, time, urllib.error, urllib.request
import pytest
from aurora_slice import board, server

def test_board_needs_a_sign_in_and_shows_the_engine():
    s = server.make()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % s.server_port
    auth = {"Authorization": "Bearer " + s.realm.token("lena", now=time.time())}
    def get(path, headers=auth):
        with urllib.request.urlopen(urllib.request.Request(base + path, headers=headers), timeout=20) as r:
            return json.load(r)
    try:
        with pytest.raises(urllib.error.HTTPError) as e:
            get("/board", {})
        assert e.value.code == 401
        empty = get("/board")
        assert empty["jobs"] == [] and empty["decide"] == [] and empty["chain_ok"]
        body = json.dumps({"text": s.app.story["request"]}).encode()
        urllib.request.urlopen(urllib.request.Request(base + "/say", body,
                               dict(auth, **{"Content-Type": "application/json"})), timeout=20).read()
        b = get("/board")
        assert [(j["id"], j["state"], len(j["open"])) for j in b["jobs"]] == [("J1", "queued", 1)]
        assert [d["job"] for d in b["decide"]] == ["J1"] and b["head"] == s.app.ledger.head() and b["chain_ok"]
        assert b["entries"][0]["seq"] == max(e["seq"] for e in b["events"])
        assert get("/board?after=%d" % b["entries"][0]["seq"])["events"] == []
        # an entry changed after it was checked is seen, and stays seen
        s.app.ledger.events[-1]["actor"] = "mallory"
        assert not board.chain_ok(s.app.ledger) and not board.chain_ok(s.app.ledger)
    finally:
        s.shutdown()
