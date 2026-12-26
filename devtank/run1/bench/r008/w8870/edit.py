import hashlib, json, re
def sub(p, old, new):
    t = open(p).read(); assert t.count(old) == 1, (p, old); open(p, "w").write(t.replace(old, new))
p = "tools/build_data.py"
sub(p, '"job.created": {"from": "str?", "id": "str", "n": "int?", "wo": "str?"}', '"job.created": {"from": "str?", "id": "str"}')
sub(p, '"reaction.add": {}', '"reaction.add": {"group": "str", "index": "int", "kind": "str"}')
sub(p, '"values": "obj", "workspace": "str", "written": "list"}', '"values": "obj", "workspace": "str", "written": "int"}')
p = "aurora_contracts/data/events.json"
d = json.load(open(p))
d["job.created"]["fields"] = {"from": "str?", "id": "str"}
d["reaction.add"]["fields"] = {"group": "str", "index": "int", "kind": "str"}; d["reaction.add"]["required"] = ["group", "index", "kind"]
d["setup.done"]["fields"]["written"] = "int"
open(p, "w").write(json.dumps(d, indent=1, sort_keys=True) + "\n")
pin = hashlib.sha256(json.dumps({k: v["fields"] for k, v in d.items()}, sort_keys=True).encode()).hexdigest()
p = "tests/test_events.py"
t = open(p).read()
t = re.sub(r'PIN = "[0-9a-f]+"', 'PIN = "%s"' % pin, t)
t = t.replace('assert [k for k, v in CATALOG.items() if not v["required"]] == ["reaction.add"]   # the mockup sends {}',
              'assert [k for k, v in CATALOG.items() if not v["required"]] == []   # no event is empty')
head = t[:t.index("# emits in the mockup whose payload")]
t = head + '''# ---- every emit site in the mockup, no exceptions --------------------------------------------------
def _load(name):
    with open(os.path.join(os.path.dirname(__file__), name)) as f:
        return json.load(f)

def test_every_mockup_emit_site_passes_the_payload_check():
    """mockup_sites.json: each site's payload, evaluated with hand-written values (tools/sample_sites.js)."""
    sites, refused = _load("mockup_sites.json"), []
    for s in sites:
        try:
            events.check_payload(s["event"], s["data"])
        except BadEvent as e:
            refused.append((s["line"], str(e)))
    assert refused == []
    listed = sorted((line, name) for name, at in _load("mockup_emits.json").items() for line, _keys in at)
    assert sorted((s["line"], s["event"]) for s in sites) == listed     # no site left out

@pytest.mark.parametrize("name,data", [("job.created", {"wo": "WO-1", "from": "inbox"}), ("job.created", {"from": "meeting", "n": 2}),
    ("decision.needed", {"title": "t", "body": "b", "source": "toast"}), ("decision.done", {"name": "n", "by": "reaction"}),
    ("reaction.add", {})])
def test_the_old_mockup_shapes_stay_refused(name, data):
    with pytest.raises(BadEvent):
        events.check_payload(name, data)
'''
open(p, "w").write(t)
p = "tests/test_drift.py"
open(p, "a").write('''
@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_mockup_sites_still_evaluate_the_same():
    """Needs node. Fails when a payload expression in the mockup changes."""
    import json, sys
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from mockup_sites import sites
    with open(os.path.join(RUN, "bench/spec/mockup.html")) as f:
        now = sites(f.read())
    with open(os.path.join(HERE, "tests", "mockup_sites.json")) as f:
        assert now == [[s["line"], s["event"], s["expr"]] for s in json.load(f)]
''')
p = "breaks.py"
t = open(p).read()
i = t.rindex("]")
add = ''' ('events', 'aurora_contracts/data/events.json', '"index": "int",\\n   "kind"', '"index": "str",\\n   "kind"'),
 ('events', 'aurora_contracts/data/events.json', '"written": "int"', '"written": "list"'),
 ('events', 'tests/mockup_sites.json', '"data":{"id":"WO-9"', '"data":{"wo":"WO-9"'),
'''
open(p, "w").write(t[:i] + add + t[i:])
