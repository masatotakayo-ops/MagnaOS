def sub(p, a, b):
    s = open(p).read(); assert s.count(a) == 1, (p, a); open(p, "w").write(s.replace(a, b))
p = "master/deploy/staging/slice_service.py"
sub(p, '''                offer_group(app, lock, p, desktop)
                if self.path == "/meeting/token":
''', '''                offer_group(app, lock, p, desktop)
                if self.path in ("/meeting/token", "/model/ask"):
                    # the room key is the AGENT's (always a Member), so judge the person who asks for it
                    perm.check(p, "write", desktop)
                if self.path == "/meeting/token":
''')
p = "master/deploy/admin_check.js"
sub(p, "['group','post','meeting','roomkey','decide']", "['group','post','meeting','roomkey','decide']") if False else None
sub(p, "['ask','budget','setting','role','group','post','meeting','roomkey','decide']", "['ask','budget','setting','role','group','post','meeting','roomkey','model','decide']")
sub(p, "/* after a restart of the slice: the same old token */", '''/* the plant phase starts its own stack: only the wizard's four people and two desktops */
async function seed(){ const person=(u,role,desks)=>({name:u+' Test',email:u+'@acme.test',username:u,password:PW,role,desktops:desks});
 const s=await raw('POST','/setup',null,{code:CODE,workspace:'Acme Robotics',desktops:['Lab','Yard'],model:'stand-in',
  owner:person('omar','Owner',['Lab','Yard']),people:[person('ada','Admin',['Lab','Yard']),person('bob','Admin',['Lab']),person('lena','Member',['Lab'])]});
 ok('setup makes 4 people and 2 desktops', s[0]===200&&s[1].people===4, s[0]);
 await raw('POST','/say',(await signIn('lena')).access,{text:'why is rain wet',desktop:'lab'}); }
/* after a restart of the slice: the same old token */''')
sub(p, "({main,again,pick,plant,naive,outage})[mode](b)", "({main,again,seed,pick,plant,naive,outage})[mode](b)")
p = "master/deploy/admin_check.sh"
s = open(p).read()
s = s.replace('# sh deploy/admin_check.sh <project> : one command against an EMPTY stack, ends with down -v. Use a fresh copy\n# of the tree: it removes the door check from aurora_slice/admin.py to prove the check can see it.',
 '# sh deploy/admin_check.sh <project> live|plants : one command against an EMPTY stack, ends with down -v. Use a\n# fresh copy of the tree for each: "plants" breaks the served code on purpose to prove the checks can see it.')
s = s.replace('D=$(cd "$(dirname "$0")" && pwd); P=$1\n', 'D=$(cd "$(dirname "$0")" && pwd); P=$1; K=$2\ncase $K in live|plants) ;; *) echo "say live or plants"; exit 2;; esac\n')
s = s.replace('run() { timeout 150 node', 'run() { timeout ${T:-150} node')
a = s.index("run main || R=1"); b = s.index('# second plant: the page code')
s = s[:a] + '''if [ $K = live ]; then
run main || R=1; at "admin checks"
# restart first: the old token lives 300 s, and the check wants "your role changed", not "expired"
$C restart slice >/dev/null 2>&1; timeout 120 $C up -d --wait slice >/dev/null 2>&1; at "slice restarted"
run again || R=1
T=420 run outage || R=1; at "outage checks"
$C exec -T -e PYTHONDONTWRITEBYTECODE=1 slice python - < "$D/admin_ledger.py" || R=1
else
run seed || R=1; at "people made"
''' + s[b:]
s = s.replace('$C logs slice 2>&1 | grep -i -E "error|traceback" | head -5\n', 'fi\n$C logs slice 2>&1 | grep -i -E "error|traceback" | head -5\n')
s = s.replace('echo "admin_check: exit $R"', 'echo "admin_check $K: exit $R"')
open(p, "w").write(s)
p = "master/deploy/admin_check.js"
sub(p, "execSync('timeout 200 '+DC+' up -d --wait keycloak',{stdio:'ignore'});",
 "const health=()=>execSync(\"docker inspect -f '{{.State.Health.Status}}' $(\"+DC+\" ps -q keycloak)\",{encoding:'utf8'}).trim(); for(let n=0;n<70&&health()!=='healthy';n++) await pg.waitForTimeout(5000); ok('Keycloak is healthy again', health()==='healthy', health());")
