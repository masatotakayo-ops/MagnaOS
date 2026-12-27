"""Rollback to an older signed head and a stolen ledger key, against a witness kept outside the folder."""
import json, os, shutil
import pytest
from aurora_contracts import events
from aurora_slice import core, ed25519, verify
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

def story(tmp_path, monkeypatch):
    monkeypatch.setenv("AURORA_WITNESS", str(tmp_path / "outside"))
    s = core.Slice(core.load_story(), str(tmp_path / "slice"))
    me = person(s.story)
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    assert s.jobs["J1"].state == "done"
    return s

def resign(folder, entries):
    """What a holder of ledger.key can write: a chain and head that verify."""
    with open(os.path.join(folder, "ledger.key"), "rb") as f:
        key = f.read()
    pub, prev = ed25519.public(key), ""
    with open(os.path.join(folder, "ledger.jsonl"), "w") as f:
        for i, e in enumerate(entries):
            e = dict(e, seq=i, prev=prev)
            e["sig"] = ed25519.sign(key, events._body(e), pub).hex()
            f.write(json.dumps(e, sort_keys=True) + "\n")
            prev = events.Ledger._hash(e)
    head = {"count": len(entries), "head": prev}
    head["sig"] = ed25519.sign(key, json.dumps(head, sort_keys=True).encode(), pub).hex()
    with open(os.path.join(folder, "head.json"), "w") as f:
        json.dump(head, f)

def run(folder, witness=None):
    return verify.main([folder] + (["--witness", witness] if witness else []))

def test_every_rollback_point_and_a_rewritten_history(tmp_path, monkeypatch):
    s = story(tmp_path, monkeypatch)
    outside = str(tmp_path / "outside")
    _p, entries = check_folder(s.folder)
    total = len(entries)
    assert run(s.folder, outside) == 0
    alone = caught = 0
    for n in range(1, total):                      # every older signed head of this story
        old = str(tmp_path / ("back%d" % n))
        shutil.copytree(s.folder, old)
        os.remove(os.path.join(old, "state.json"))
        resign(old, entries[:n])
        alone += check_folder(old)[0] == []
        caught += run(old, outside) == 1
    print("rollback points %d: ledger alone accepts %d, with witness refused %d" % (total - 1, alone, caught))
    assert alone == total - 1 == caught
    forged = str(tmp_path / "forged")
    shutil.copytree(s.folder, forged)
    os.remove(os.path.join(forged, "state.json"))
    resign(forged, [dict(e, actor="mallory") if i == total // 2 else e for i, e in enumerate(entries)])
    assert check_folder(forged)[0] == [] and run(forged, outside) == 1
    resign(forged, entries + [dict(entries[-1])] * 2)              # two invented entries past the witness
    assert check_folder(forged)[0] == [] and run(forged, outside) == 1
    resign(forged, entries + [dict(entries[-1])])                  # LIMIT: one entry past the witness passes
    assert run(forged, outside) == 0

def test_the_slice_refuses_to_start_on_a_rolled_back_ledger(tmp_path, monkeypatch):
    s = story(tmp_path, monkeypatch)
    _p, entries = check_folder(s.folder)
    resign(s.folder, entries[:-3])
    with pytest.raises(events.BadEvent, match="rolled back"):
        core.Slice(core.load_story(), s.folder)

def test_edited_witness_notes_are_refused(tmp_path, monkeypatch):
    s = story(tmp_path, monkeypatch)
    path = tmp_path / "outside" / "heads.jsonl"
    path.write_text(path.read_text().replace('"head": "', '"head": "0', 1))
    assert run(s.folder, str(tmp_path / "outside")) == 1

def test_a_note_without_the_witness_signature_is_refused(tmp_path, monkeypatch):
    s = story(tmp_path, monkeypatch)
    path = tmp_path / "outside" / "heads.jsonl"
    lines = path.read_text().splitlines()
    note = json.loads(lines[-1])
    lines[-1] = json.dumps(dict(note, sig="00" * 64))        # same count and head, forged signature
    path.write_text("\n".join(lines) + "\n")
    assert run(s.folder, str(tmp_path / "outside")) == 1
