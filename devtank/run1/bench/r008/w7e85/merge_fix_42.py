import json, pathlib, shutil, subprocess, sys
M = pathlib.Path("master"); R7 = pathlib.Path("../../r007"); SPEC = pathlib.Path("../../spec")
def sub(path, old, new, n=1):
    p = M / path; s = p.read_text(); assert old in s, (path, old); p.write_text(s.replace(old, new, n))

# ---- slot 3: the mockup is wrong at all four sites
(M / "tools/mockup_fix.py").write_text('''#!/usr/bin/env python3
"""Corrections to the mockup so every emit fits the event contract. Safe to run twice.
Usage: mockup_fix.py <mockup.html> <out.html>"""
import sys
FIXES = [
 # a job always has an id
 ("AUR.emit('job.created',{wo:i.job,from:'inbox'});", "AUR.emit('job.created',{id:i.job,from:'inbox'});"),
 ("AUR.emit('job.created',{from:'meeting',n:r.jobs.length});",
  "r.jobs.forEach(j=>AUR.emit('job.created',{id:j,from:'meeting'}));"),
 # a notice is not a decision: only the pending list raises decision.needed
 ("if(dec){ lastDec=Date.now(); AUR.emit('decision.needed',{title,body,source:'toast'}); } return el; };", "return el; };"),
 # an approval by reaction names the decision and its outcome
 ("AUR.emit('decision.done',{name:m.appr.t,by:'reaction'});",
  "AUR.emit('decision.done',{id:m.appr.id||'appr-'+curG().id+'-'+curG().msgs.indexOf(m),outcome:'approved',name:m.appr.t,by:'reaction'});"),
 # a reaction says what it is on
 ("AUR.emit('reaction.add',{});", "AUR.emit('reaction.add',{id:curG().id+'-'+b.dataset.tmrxadd,emoji:'thumb'});"),
 # demo events carry the same fields as real ones
 ("'record.start':()=>({}),", "'record.start':()=>({at:Date.now()}),"),
 ("'record.stop':()=>({}),", "'record.stop':()=>({steps:4}),"),
]

def fix(text):
    for old, new in FIXES:
        if text.count(old) == 1:
            text = text.replace(old, new)
        elif new not in text or (old in text and old not in new):
            raise SystemExit("mockup changed, fix does not apply: " + old[:60])
    return text

if __name__ == "__main__":
    open(sys.argv[2], "w").write(fix(open(sys.argv[1]).read()))
''')
# "return el; };" is its own replacement text, so check idempotence on the real file below
p = M / "tools/mockup_emits.py"
sub("tools/mockup_emits.py", 'print(json.dumps(emits(open(sys.argv[1]).read()), sort_keys=True))',
    'from mockup_fix import fix\n    print(json.dumps(emits(fix(open(sys.argv[1]).read())), sort_keys=True))')
(M / "tools/capture_events.js").write_text('''// Run the corrected mockup, drive its event sites, and save every payload it really emits.
// Usage: node capture_events.js <mockup.html> <out.json>
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900}});
 await p.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await p.goto('file://'+path.resolve(process.argv[2])+'?noboot'); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ window.SEEN=[]; AUR.on('*',e=>SEEN.push({type:e.type,data:JSON.parse(JSON.stringify(e.data))})); });
 const step=async(f,ms=400)=>{ try{ await p.evaluate(f); }catch(e){ console.error('step failed: '+e.message.split('\\n')[0]); } await p.waitForTimeout(ms); };
 await step(()=>AUR.cmds.flatMap(f=>f()||[]).filter(c=>/demo event|budget warning|policy block/i.test(c.l)).forEach(c=>c.r()),2000);
 await step(()=>SETX.set('me.sound',false));
 await step(()=>TEACH.start(),6000); await step(()=>TEACH.finish(),6000);
 await step(()=>TEACH.start(),3500); await step(()=>TEACH.discard());
 await step(()=>TEACH.switchTo(1),1500); await step(()=>TEACH.switchTo(0),1500);
 await step(()=>WIZ.open('company'),600); await step(()=>WIZ.finish(),800);
 const click=async sel=>{ await step('(()=>{const e=document.querySelector('+JSON.stringify(sel)+'); if(!e) throw new Error("no "+'+JSON.stringify(sel)+'); e.click();})()'); };
 await step(()=>{ const d=document.querySelector('[data-dock="groups"]'); if(d) d.click(); },1200);
 for(let i=0;i<3;i++) await click('[data-tmrxadd]');
 await step(()=>{ const d=document.querySelector('[data-dock="inbox"]'); if(d) d.click(); },1200);
 await click('[data-ucact="job"]:not([disabled])');
 const out=await p.evaluate(()=>SEEN);
 fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1)+'\\n'); console.log('captured',out.length,'events of',new Set(out.map(e=>e.type)).size,'types'); await b.close();
})();
''')
sub("tests/test_drift.py", "def _playwright():", '''def _playwright():''')
p = M / "tests/test_drift.py"; p.write_text(p.read_text() + '''
@pytest.mark.skipif(not (RUN and _playwright()), reason="set AURORA_RUN; needs node and playwright")
def test_every_payload_the_running_mockup_emits_passes(tmp_path):
    import json
    from aurora_contracts.events import check_payload
    page, out = tmp_path / "mockup.html", tmp_path / "events.json"
    run(os.path.join(HERE, "tools", "mockup_fix.py"), os.path.join(RUN, "bench/spec/mockup.html"), str(page))
    r = subprocess.run(["node", os.path.join(HERE, "tools", "capture_events.js"), str(page), str(out)],
                       capture_output=True, text=True, timeout=150)
    assert r.returncode == 0, r.stderr
    seen = json.loads(out.read_text())
    assert len({e["type"] for e in seen}) >= 25
    for e in seen:
        check_payload(e["type"], e["data"])
''')
s = (M / "tests/test_events.py").read_text()
a = s.index("# emits in the mockup whose payload"); z = s.index("def test_mockup_payload_keys_fit_the_contract")
s = s[:a] + s[z:]
s = s.replace("def test_mockup_payload_keys_fit_the_contract():", "def test_every_mockup_emit_site_fits_the_contract():")
s = s.replace("    misfits = set()\n", "    misfits = set()\n    assert sum(len(v) for v in seen.values()) == 51\n").replace("assert misfits == MOCKUP_MISFITS", "assert misfits == set()")
(M / "tests/test_events.py").write_text(s)
out = subprocess.run([sys.executable, "-B", str(M / "tools/mockup_emits.py"), str(SPEC / "mockup.html")], capture_output=True, text=True, check=True).stdout
(M / "tests/mockup_emits.json").write_text(out)

# ---- E0042: adapter checks what agentd sees, RS256 front, socket tests
for f in ("aurora_contracts/front.py", "aurora_contracts/adapters/agentverse.py", "tests/test_front_http.py"):
    shutil.copy(R7 / "w5753/master" / f, M / f)
for f in ("aurora_contracts/identity.py", "tests/test_identity.py", "tests/mock_cloudd.py"):
    (M / f).unlink()
t = "tests/test_front_http.py"
sub(t, 'ROUTES = json.load(f)["routes"]', 'ROUTES = list(json.load(f).items())')
sub(t, '    token(realm_access={"roles": ["Viewer", "Owner"]}), token(realm_access={"roles": []}),\n',
       '    token(realm_access={"roles": ["Viewer", "Owner"]}), token(realm_access={"roles": []}),\n    hs256_with_the_public_key(), token(realm_access={}), token(realm_access={"roles": ["offline_access"]}),\n')
sub(t, 'def verify(t):', '''def hs256_with_the_public_key():
    """The classic confusion: sign with HMAC, using the published key as the secret."""
    import hmac
    msg = enc(b'{"alg":"HS256","kid":"k1"}') + "." + token().split(".")[1]
    secret = json.dumps({"n": REALM[0], "e": REALM[1]}).encode()
    return msg + "." + enc(hmac.new(secret, msg.encode(), hashlib.sha256).digest())

def verify(t):''')
p = M / t; p.write_text(p.read_text() + '''
@pytest.mark.parametrize("link,target,path", [
    ("out.txt", "{out}/new.txt", "out.txt"),              # dangling link to a file not yet there
    ("here", "{out}", "here/new.txt"),                    # link to a folder outside
    ("deep", "../outside/gone/new.txt", "deep"),          # dangling, relative
    ("a", "b", "a"),                                      # chain that ends outside
])
def test_a_link_out_of_the_project_is_refused_before_cloudd(mock, ledger, tmp_path, link, target, path):
    root, out = tmp_path / "project", tmp_path / "outside"
    root.mkdir(); out.mkdir()
    if link == "a":
        os.symlink(str(out / "gone"), root / "b")
    os.symlink(target.format(out=out), root / link)
    ad = A.AgentVerse(http_transport("http://127.0.0.1:%d" % mock.server_port), Gate(), ledger, lambda n: str(root))
    for op in ("write_file", "read_file"):
        args = {"name": "p", "path": path}
        if op == "write_file":
            args["content"] = "x"
        assert "leaves the project" in refused(ad, mock, token(), op, args)

def test_a_link_inside_the_project_still_works(mock, ledger, tmp_path):
    os.symlink("real.txt", tmp_path / "alias")
    ad = A.AgentVerse(http_transport("http://127.0.0.1:%d" % mock.server_port), Gate(), ledger, lambda n: str(tmp_path))
    front_call(ad, token(), verify, "write_file", "plant", {"name": "p", "path": "alias", "content": "x"})
    assert [s[2] for s in mock.seen] == [b"x"]
''')
s = (M / "breaks.py").read_text()
s = "".join(l for l in s.splitlines(True) if not l.startswith(" ('identity',"))
F, AV = "aurora_contracts/front.py", "aurora_contracts/adapters/agentverse.py"
brk = [("front", F, 'if h["alg"] != "RS256":', 'if False:'),
       ("front", F, 'if len(raw) != size or s >= n:', 'if False:'),
       ("front", F, 'if not hmac.compare_digest(pow(s, e, n).to_bytes(size, "big"), want):', 'if False:'),
       ("front", F, ' or not now < c["exp"]', ''),
       ("front", F, 'c["iss"] != issuer or ', ''),
       ("front", F, 'audience not in aud or ', ''),
       ("front", F, 'if len(roles) != 1 or', 'if not roles or'),
       ("front", F, 'return adapter.call(verify(token) if token else None,', 'return adapter.call(perm.Principal("x", "Owner"),'),
       ("adapters/agentverse", AV, ' or rel != rel.strip()', ''),
       ("adapters/agentverse", AV, 'rel.startswith(("/", "~"))', 'rel.startswith("/")'),
       ("adapters/agentverse", AV, 'if full != base and not full.startswith(base + os.sep):', 'if False:'),
       ("adapters/agentverse", AV, 'if op.name == "write_file":', 'if False:')]
rows = "".join(" %r,\n" % (b,) for b in brk)
assert s.rstrip().endswith("]"); (M / "breaks.py").write_text(s.rstrip()[:-1] + rows + "]\n")
sub("check.py", '"identity"', '"front"') if '"identity"' in (M / "check.py").read_text() else None
p = M / "check.py"; p.write_text(p.read_text().replace("identity", "front"))
p = M / "tools/l3check.py"; p.write_text(p.read_text().replace("permissions identity gate", "permissions front gate"))
