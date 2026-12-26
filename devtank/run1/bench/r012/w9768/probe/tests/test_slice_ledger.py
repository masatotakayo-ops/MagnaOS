import functools, json, os, shutil
import pytest
from aurora_contracts import events
from aurora_slice import ed25519, ledger as L, story

def complete(led, label):
    """The ledger replayed must equal the live state. This commits nothing itself."""
    told, live = L.replay(led.events), json.loads(json.dumps(led.snapshot()))
    bad = sorted(k for k in set(told) | set(live) if told.get(k, "<none>") != live.get(k, "<none>"))
    assert not bad, "%s: not on record: %s" % (label, bad[:4])

@pytest.fixture(scope="module")
def done(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("s") / "run")
    steps = []
    led = story.run(folder, mock=True, check=lambda l, s: (steps.append(s), complete(l, s)))
    return folder, led, steps

def test_rfc8032_vectors():
    k = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    assert ed25519.public(k).hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    sig = ed25519.sign(k, b"")
    assert sig.hex().startswith("e5564300c360ac729086e2cc806e828a") and sig.hex().endswith("5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    assert ed25519.verify(ed25519.public(k), b"", sig) and not ed25519.verify(ed25519.public(k), b"x", sig)
    k = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
    assert ed25519.sign(k, b"\x72").hex().startswith("92a009a9f0d4cab8720e820b5f642540")

def test_same_bytes_as_the_cryptography_library():
    c = pytest.importorskip("cryptography.hazmat.primitives.asymmetric.ed25519")
    for i in range(20):
        k, m = os.urandom(32), os.urandom(i * 7)
        assert c.Ed25519PrivateKey.from_private_bytes(k).sign(m) == ed25519.sign(k, m)

def test_every_step_is_on_record_and_the_folder_verifies(done):
    folder, led, steps = done
    assert len(steps) >= 20 and L.check_folder(folder, state=True)[0] == []
    assert [e["type"] for e in led.feed()].count("verify.pass") == 1
    assert all(e["type"] in events.CATALOG for e in led.feed())

def test_approval_changes_the_disk_and_denial_does_not(done):
    folder, led, _ = done
    assert sorted(os.listdir(os.path.join(folder, "outbox"))) == ["sent.txt"]
    assert sorted(os.listdir(os.path.join(folder, "worker-files"))) == ["report.txt"]
    told = L.replay(led.events)
    assert told["jobt1.state"] == "done" and told["jobt2.state"] == "failed"
    assert "outbox.file[sent.txt]" in told and "outbox.file[never.txt]" not in told

def mutants(lines):
    for i in range(len(lines)):
        e = json.loads(lines[i])
        yield "delete %d" % i, lines[:i] + lines[i + 1:]
        yield "edit %d" % i, lines[:i] + [json.dumps(dict(e, actor=e["actor"] + "x"), sort_keys=True)] + lines[i + 1:]
        yield "twice %d" % i, lines[:i + 1] + lines[i:]
        if i:
            yield "swap %d" % i, lines[:i - 1] + [lines[i], lines[i - 1]] + lines[i + 1:]
            yield "cut to %d" % i, lines[:i]

def test_every_tampered_file_fails(done, tmp_path, monkeypatch):
    folder, _, _ = done
    monkeypatch.setattr(ed25519, "verify", functools.lru_cache(maxsize=None)(ed25519.verify))
    lines = open(os.path.join(folder, "ledger.jsonl")).read().splitlines()
    bad = str(tmp_path / "bad")
    shutil.copytree(folder, bad)
    n = 0
    for name, m in mutants(lines):
        open(os.path.join(bad, "ledger.jsonl"), "w").write("\n".join(m) + "\n")
        assert L.check_folder(bad)[0], name
        n += 1
    print("tampered ledgers caught:", n)

def test_a_rewrite_signed_with_another_key_fails(done, tmp_path):
    folder, led, _ = done
    other = os.urandom(32)
    entries, prev = [dict(e) for e in led.events], ""
    entries[5] = dict(entries[5], actor="mallory")
    for e in entries:
        e["prev"] = prev
        e["sig"] = ed25519.sign(other, events._body(e)).hex()
        prev = events.Ledger._hash(e)
    bad = str(tmp_path / "bad")
    shutil.copytree(folder, bad)
    open(os.path.join(bad, "ledger.jsonl"), "w").write("".join(json.dumps(e) + "\n" for e in entries))
    assert L.check_folder(bad)[0]

def test_the_contract_test_keys_let_any_verifier_forge():
    """Why the slice does not use events.hmac_keys: whoever can check can also rewrite."""
    led = events.Ledger(*events.hmac_keys())
    led.emit("work.started", "mo", "plant", data={"id": "a"})
    sign, _ = events.hmac_keys()
    led.events[0]["actor"] = "olga"
    led.events[0]["sig"] = sign("olga", events._body(led.events[0]))
    assert led.check()

def test_changed_file_or_state_fails(done, tmp_path):
    folder, _, _ = done
    bad = str(tmp_path / "bad")
    shutil.copytree(folder, bad)
    dump = json.load(open(os.path.join(bad, "state.json")))
    dump["folders"] = {"outbox": os.path.join(bad, "outbox"), "workerfiles": os.path.join(bad, "worker-files")}
    json.dump(dump, open(os.path.join(bad, "state.json"), "w"))
    assert L.check_folder(bad, state=True)[0] == []
    open(os.path.join(bad, "outbox", "never.txt"), "w").write("x")
    assert "outbox" in L.check_folder(bad, state=True)[0][0]
    os.remove(os.path.join(bad, "outbox", "never.txt"))
    dump["state"]["jobt2.state"] = "done"
    json.dump(dump, open(os.path.join(bad, "state.json"), "w"))
    assert "jobt2.state" in L.check_folder(bad, state=True)[0][0]

def test_a_restart_appends_to_the_same_chain_and_a_bad_one_is_refused(done, tmp_path):
    folder, led, _ = done
    bad = str(tmp_path / "bad")
    shutil.copytree(folder, bad)
    again = L.WorkLedger(bad)
    again.emit("work.started", "mo", "plant", data={"id": "next"})
    assert len(again.events) == len(led.events) + 1 and L.check_folder(bad)[0] == []
    text = open(os.path.join(bad, "ledger.jsonl")).read().replace('"olga"', '"mo"', 1)
    open(os.path.join(bad, "ledger.jsonl"), "w").write(text)
    with pytest.raises(events.BadEvent):
        L.WorkLedger(bad)

def test_an_old_signed_head_rolls_the_chain_back_unnoticed(tmp_path):
    """Known limit: only an anchor kept outside this folder catches a rollback."""
    led = L.WorkLedger(str(tmp_path))
    led.emit("work.started", "mo", "plant", data={"id": "a"})
    old = {n: open(tmp_path / n).read() for n in ("ledger.jsonl", "head.json")}
    led.emit("work.started", "mo", "plant", data={"id": "b"})
    for n, t in old.items():
        (tmp_path / n).write_text(t)
    assert L.check_folder(str(tmp_path))[0] == []

@pytest.mark.skipif(not os.environ.get("SLICE_LIVE"), reason="set SLICE_LIVE=1: real NOCA, about 50 s")
def test_live_noca(tmp_path):
    story.run(str(tmp_path / "run"), check=complete)
    assert L.check_folder(str(tmp_path / "run"), state=True)[0] == []
