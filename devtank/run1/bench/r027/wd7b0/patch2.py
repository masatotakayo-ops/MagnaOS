def sub(p, a, b):
    s = open(p).read(); assert s.count(a) == 1, (p, a); open(p, "w").write(s.replace(a, b))
p = "tests/test_admin.py"
open(p, "a").write('''
# a wizard-made workspace: tokens carry the Keycloak subject, AURORA calls people by name
NAMES = {n: {"sub": "kc-" + n, "role": r, "desktops": ["plant"]}
         for n, r in (("omar", "Owner"), ("ada", "Admin"), ("lena", "Member"))}

class SubKC(KC):
    def __init__(self):
        self.role = {"kc-" + n: r["role"] for n, r in NAMES.items()}

def wizard(tmp_path, kc):
    top = workspace.Workspace(str(tmp_path))
    boards = desktops.Desktops(str(tmp_path), lambda d, s, f: core.Slice(s, f, holder=top.settings))
    return admin.Admin(top, kc, boards, clock=lambda: 1000.0, people=lambda: NAMES)

def test_wizard_people_keep_their_names_and_the_door_reads_the_subject(tmp_path):
    kc = SubKC()
    o = wizard(tmp_path, kc)
    shown = {u["id"]: u["offer"] for u in o.view(ADA)["users"]}
    assert sorted(shown) == ["ada", "lena", "omar"] and shown["ada"] == []      # own row, by name
    assert demote(o, uid="ada")["role"] == "Viewer"
    assert kc.role["kc-ada"] == "Viewer"
    with pytest.raises(perm.Refused):
        o.door(person("kc-ada", "Admin", "plant"), token(990))

def test_the_roster_follows_the_role(tmp_path):
    o = wizard(tmp_path, SubKC())
    demote(o, uid="lena")
    seen = o.roster(NAMES)
    assert seen["lena"]["role"] == "Viewer" and NAMES["lena"]["role"] == "Member"

    class App:
        roster = staticmethod(lambda: seen)
    assert desktops.on_desktop(App, "plant") == ["ada", "omar"]                 # no longer in the group set-up
''')
p = "aurora_slice/admin_screen.js"
sub(p, "const get=async u=>{ const r=await fetch(u); return [r.ok,await r.json()]; };",
 "const get=async u=>{ const r=await fetch(u); const o=await r.json(); if(r.status===503) o.error='The Admin center cannot reach the people directory. It will try again.'; return [r.ok,o]; };")
sub(p, "note=r.ok?(o.held?'Held. Approve it to apply.':'Done.'):'Refused: '+o.error;",
 "note=r.ok?(o.held?'Held. Approve it to apply.':'Done.'):r.status===503?'Nothing changed: the people directory cannot be reached.':'Refused: '+o.error;")
p = "deploy/admin_check.js"
sub(p, "const {CODE,PW,SAVE,SHOTS}=process.env,", "const {CODE,PW,SAVE,SHOTS,DC}=process.env, {execSync}=require('child_process'),")
sub(p, "r.on('error',rej); if(b) r.write(b); r.end(); });", "r.setTimeout(90000,()=>r.destroy(new Error('no answer in 90 s: '+path))); r.on('error',rej); if(b) r.write(b); r.end(); });")
sub(p, "status of (401|403|409)", "status of (401|403|409|503)")
sub(p, "['everywhere','GET','/workspace']]){", """['everywhere','GET','/workspace'],
   ['board','GET','/board?desktop=lab'],['desktops','GET','/desktops'],['settings','GET','/settings'],['team','GET','/team?desktop=lab'],['meetings','GET','/meetings?desktop=lab'],
   ['group','POST','/team/group',{desktop:'lab',name:'door test',people:[],agents:[]}],['post','POST','/team/post',{desktop:'lab',group:'none',text:'hello'}],
   ['meeting','POST','/meeting/start',{desktop:'lab',name:'door test'}],['roomkey','POST','/meeting/token',{desktop:'lab',room:'lab-x'}],['model','POST','/model/ask',{desktop:'lab',text:'hello'}],['decide','POST','/decide',{desktop:'lab',id:'none',decision:'approve'}]]){""")
sub(p, "const codes=d=>", "const N=18, dead=d=>Object.values(d).length===N&&Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1]));\nconst codes=d=>")
sub(p, "ok('control, ada as Admin: admin, ask, budget, setting all accepted', d.admin[0]===200&&d.ask[0]===200&&d.budget[0]===200&&d.setting[0]===200, codes(d));",
 "ok('control, ada as Admin: no door answers 401; admin, ask, budget, setting accepted', Object.values(d).every(v=>v[0]!==401)&&d.admin[0]===200&&d.ask[0]===200&&d.budget[0]===200&&d.setting[0]===200, codes(d));")
sub(p, "ok('ada demoted: her old token is refused on 7 of 7 doors at once', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d));",
 "ok('ada demoted: her old token is refused on '+N+' of '+N+' doors at once', dead(d), codes(d));")
sub(p, "['ask','budget','setting','role'].every(k=>d[k][0]===409), codes(d));", "['ask','budget','setting','role','group','post','meeting','roomkey','decide'].every(k=>d[k][0]===409), codes(d));")
sub(p, "ok('after a slice restart the old token is still refused on 7 of 7', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d)); }",
 "ok('after a slice restart the old token is still refused on '+N+' of '+N, dead(d), codes(d)); }")
sub(p, "ok('bob demoted: his old token is refused on 7 of 7 doors at once', Object.values(d).every(v=>v[0]===401), codes(d)); }",
 """ok('bob demoted: his old token is refused on '+N+' of '+N+' doors at once', dead(d), codes(d)); }
/* E0141 folded as written: the door reads the renamed person and Keycloak rows keep their subjects. MUST fail. */
async function naive(){ const o=await signIn('omar'), v=await raw('GET','/admin',o.access), lena=v[1].users.find(u=>u.username==='lena');
 const h=await raw('POST','/admin/role',o.access,{user:lena.id,role:'Viewer'}), r=await raw('POST','/admin/decide',o.access,{id:h[1].held,decision:'approve'});
 ok('approve answers 200', r[0]===200, r[0]+' '+(r[1].error||'')); }
/* Keycloak stopped: expected codes GET /admin 503, approve 503, nothing changed; after start, approve 200 */
async function outage(b){ const pg=await openAdmin(b), o=await signIn('omar');
 const v=await raw('GET','/admin',o.access), ada=v[1].users.find(u=>u.username==='ada'); const h=await raw('POST','/admin/role',o.access,{user:ada.id,role:'Member'});
 ok('a change for ada is held before the outage', h[0]===200&&!!h[1].held, h[0]);
 const state=()=>execSync(DC+" ps -a --format '{{.State}}' keycloak",{encoding:'utf8'}).trim();
 execSync(DC+' stop keycloak',{stdio:'ignore'}); ok('Keycloak is stopped', state()==='exited', state());
 const a=await raw('GET','/admin',o.access); ok('outage: GET /admin answers 503', a[0]===503, a[0]);
 const d=await raw('POST','/admin/decide',o.access,{id:h[1].held,decision:'approve'}); ok('outage: approve answers 503', d[0]===503, d[0]);
 await pg.waitForFunction(()=>/cannot reach/.test(document.querySelector('[data-adm]').textContent),null,{timeout:60000}).catch(()=>{});
 const rows=await pg.locator('[data-adm-user]').count(), text=await pg.textContent('[data-adm]'); ok('outage: the window says so and shows 0 people', rows===0&&/cannot reach/.test(text), rows+' rows: '+text.slice(0,90));
 ok('Keycloak is still stopped after those checks', state()==='exited', state());
 execSync(DC+' start keycloak',{stdio:'ignore'}); execSync('timeout 200 '+DC+' up -d --wait keycloak',{stdio:'ignore'});
 let d2; for(let n=0;n<10;n++){ d2=await raw('POST','/admin/decide',(await signIn('omar')).access,{id:h[1].held,decision:'approve'}); if(d2[0]!==503) break; await pg.waitForTimeout(3000); }
 ok('after start the held change is approved: 200', d2[0]===200, d2[0]+' '+(d2[1].error||''));
 await pg.waitForFunction(()=>(document.querySelector('[data-adm-user="ada"] [data-adm-role]')||{}).textContent==='Member',null,{timeout:30000}).catch(()=>{});
 ok('the window recovers with no reload and shows ada as Member', await roleIn(pg,'ada').catch(()=>'no row')==='Member'); }""")
sub(p, "({main,again,pick,plant})[mode](b)", "({main,again,pick,plant,naive,outage})[mode](b)")
p = "deploy/admin_check.sh"
sub(p, "export NODE_PATH=", "trap 'exit 1' TERM INT\nexport DC=\"$C\" NODE_PATH=")
s = open(p).read()
i = s.index('python3 - "$D/../aurora_slice/admin.py"'); j = s.index("$C logs slice 2>&1 | grep")
again = lambda name: '$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted: %s"\n' % name
plants = '''cp "$D/staging/slice_service.py" "$SHOTS/service.py"
# plant A: only the door order is wrong (reads the renamed person). Plant B: E0141 folded as written.
python3 - "$D/staging/slice_service.py" order <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
a = "return setup.person(office.door(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time()), tok))"
assert s.count(a) == 1
open(p, "w").write(s.replace(a, "return office.door(setup.person(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time())), tok)"))
PY
''' + again("door order wrong") + '''run plant > "$SHOTS/plant.log" 2>&1
if grep -q '^PASS  approve answers 200' "$SHOTS/plant.log" && grep -q '^FAIL  bob demoted' "$SHOTS/plant.log"; then echo "PASS  plant A went red:"; else echo "FAIL  plant A did not go red where it should"; R=1; fi
sed 's/^/  [plant A] /' "$SHOTS/plant.log"
sed -i 's/people=setup.roster)$/)/' "$D/staging/slice_service.py"
''' + again("E0141 folded as written") + '''run naive > "$SHOTS/naive.log" 2>&1
if grep -q '^FAIL  approve answers 200' "$SHOTS/naive.log"; then echo "PASS  plant B went red:"; else echo "FAIL  plant B did not go red"; R=1; fi
sed 's/^/  [plant B] /' "$SHOTS/naive.log"
cp "$SHOTS/service.py" "$D/staging/slice_service.py"
'''
s = s[:i] + s[j:]
# the plants go where the door-off plant was: after the redraw plant
k = s.index("$C logs slice 2>&1 | grep")
s = s[:k] + plants + s[k:]
s = s.replace('''run main || R=1; at "admin checks"
''', '''run main || R=1; at "admin checks"
run outage || R=1; at "outage checks"
$C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - < "$D/admin_ledger.py" || R=1
''')
open(p, "w").write(s)
