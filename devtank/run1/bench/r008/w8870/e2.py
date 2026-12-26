def sub(p, old, new):
    t = open(p).read(); assert t.count(old) == 1, (p, old); open(p, "w").write(t.replace(old, new))
M = "master/"
sub(M+"tools/mockup_fix.py", '  # the two demo events that sent nothing\n', '''  # demo events that sent part of a payload, or nothing
  ("'record.step':()=>({label:'Opened the supplier portal'})", "'record.step':()=>({label:'Opened the supplier portal',index:1})", 1),
  ("'record.blocked':()=>({reason:'A password field was skipped'})", "'record.blocked':()=>({reason:'A password field was skipped',label:'Password'})", 1),
  ("'workflow.created':()=>({id:'wf-demo',name:'Morning yield brief'})", "'workflow.created':()=>({id:'wf-demo',name:'Morning yield brief',steps:['Read','Send']})", 1),
  ("'workflow.scheduled':()=>({id:'wf-demo',when:'Weekdays at 07:00'})", "'workflow.scheduled':()=>({id:'wf-demo',when:'Weekdays at 07:00',next:null})", 1),
  ("'workflow.run':()=>({id:'wf-demo'})", "'workflow.run':()=>({id:'wf-demo',name:'Morning yield brief'})", 1),
  ("'workspace.switch':()=>({name:['Plant floor','Quality','Suppliers'][Math.floor(Math.random()*3)]})", "'workspace.switch':()=>({name:['Plant floor','Quality','Suppliers'][Math.floor(Math.random()*3)],from:'Plant floor',index:1})", 1),
''')
sub(M+"tools/mockup_sites.py", 'if __name__ == "__main__":\n    print(json.dumps(sites(open(sys.argv[1]).read())))', '''def demo_table(t):
    """The text of the mockup's DEMO object: payloads sent by the demo commands through AUR.emit(k,d)."""
    i = t.index("const DEMO={") + len("const DEMO=")
    return t[i:t.index("\\n };", i) + 3]

if __name__ == "__main__":
    t = open(sys.argv[1]).read()
    print(json.dumps(demo_table(t) if sys.argv[2:] == ["--demo"] else sites(t)))''')
sub(M+"tools/sample_sites.js", "// Usage: node sample_sites.js <mockup.html> > ../tests/mockup_sites.json   (values are written by hand, not from the contract)",
    "// Usage: node sample_sites.js <mockup.html> [--demo] > ../tests/mockup_sites.json (or mockup_demo.json)\n// Values are written by hand, not from the contract.")
sub(M+"tools/sample_sites.js", "const sites = JSON.parse(", """const read = a => JSON.parse(execFileSync('python3', ['-B', path.join(__dirname, 'mockup_sites.py'), ...a]));
if (process.argv[3] === '--demo') {
  const table = new Function('demoId', 'return (' + read([process.argv[2], '--demo']) + ')')(() => 'mail');
  const rows = Object.entries(table).map(([event, f]) => JSON.stringify({ event, data: f() }).replace(/"(Plant floor|Quality|Suppliers)","from"/, '"Quality","from"'));
  process.stdout.write('[\\n' + rows.join(',\\n') + '\\n]\\n'); process.exit(0);
}
const sites = JSON.parse(""")
p = M+"tests/test_events.py"
sub(p, '@pytest.mark.parametrize("name,data", [("job.created"', '''def test_every_demo_event_in_the_mockup_passes_the_payload_check():
    """The demo commands send through one generic site, AUR.emit(k,d). mockup_demo.json holds what each sends."""
    demo, refused = _load("mockup_demo.json"), []
    for d in demo:
        try:
            events.check_payload(d["event"], d["data"])
        except BadEvent as e:
            refused.append(str(e))
    assert refused == [] and len(demo) == 21

@pytest.mark.parametrize("name,data", [("job.created"''')
sub(M+"tests/test_drift.py", '        assert now == [[s["line"], s["event"], s["expr"]] for s in json.load(f)]\n', '''        assert now == [[s["line"], s["event"], s["expr"]] for s in json.load(f)]

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_mockup_demo_events_still_match():
    """Needs node."""
    import json
    out = subprocess.run(["node", os.path.join(HERE, "tools", "sample_sites.js"), os.path.join(RUN, "bench/spec/mockup.html"), "--demo"],
                         capture_output=True, text=True, check=True).stdout
    with open(os.path.join(HERE, "tests", "mockup_demo.json")) as f:
        was = json.load(f)
    strip = lambda rows: [(d["event"], sorted((k, v) for k, v in d["data"].items() if k != "at")) for d in rows]
    assert strip(json.loads(out)) == strip(was)
''')
sub(M+"breaks.py", ''' ('events', 'tests/mockup_sites.json',''', ''' ('events', 'tests/mockup_demo.json', '"index":1}', '"step":1}'),
 ('events', 'tests/mockup_sites.json',''')
