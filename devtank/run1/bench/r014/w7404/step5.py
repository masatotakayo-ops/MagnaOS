# trunk open slots: budget stops a job before its first effect and warns past 80 percent; both themes, a second Scape, Reject
from lib import sub
C = "aurora_slice/core.py"
# the contract stays as it is: architecture.md line 80 says a warning comes on going PAST 80 percent
sub(C, '''        self.plan[jid] = {"asker": encode(p), "desktop": desktop, "text": text}''', '''        spent = sum(j.spent_money for j in self.jobs.values() if j.desktop == desktop)
        self.plan[jid] = {"asker": encode(p), "desktop": desktop, "text": text,   # budget: what the desktop has left
                          "budget": s.get("budget", 1.0) - spent, "cost": s.get("cost", 0.0)}''')
sub(C, '''("mock",), 1.0, 10,
                  ledger''', '''("mock",), plan["budget"], 10,
                  ledger''')
sub(C, '''        p = restore.who(self.plan[job.id]["asker"])
        try:
            self.noca.call(p, "run", job.desktop, self._args(job))
        except''', '''        p = restore.who(self.plan[job.id]["asker"])
        if self.plan[job.id]["cost"] > job.budget_money - job.spent_money:      # before the first effect
            self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                             data={"cat": "budget", "act": "refused: cost is over the desktop budget", "obj": job.id})
            job.give_up("aurora")
            return
        try:
            self.noca.call(p, "run", job.desktop, self._args(job))
        except''')
sub(C, '''        if not started:
            self._regrant(x)''', '''        if not job.spent_requests:
            job.spend(money=self.plan[job.id]["cost"])      # refused past the limit, warns past 80 percent
        if not started:
            self._regrant(x)''')
sub(C, '''            x["ran"] = True
        if not job.spent_requests:
            job.spend()
''', '''            x["ran"] = True
''')
open("master/tests/test_budget.py", "w").write('''"""The desktop budget stops a job before anything happens, and budget.warn comes past 80 percent."""
import pytest
from aurora_contracts import permissions as perm
from test_slice import start, recorded

def run(budget, cost):
    s, me = start()
    s.story["budget"], s.story["cost"] = budget, cost
    for words in (s.story["request"], "approve the start", "approve the send"):
        try:
            s.say(words, me)
        except perm.Refused:
            pass
    return s, me, [e for e in s.ledger.feed() if e["type"] == "budget.warn"]

@pytest.mark.parametrize("budget,cost", [(1.0, 2.0), (1.0, 1.01), (0.0, 0.01)])
def test_a_job_over_budget_has_no_effect_at_all(budget, cost):
    s, _me, warns = run(budget, cost)
    assert s.jobs["J1"].state == "failed" and s.noca_mock.tasks == {} and s.buzz_mock.log == [] == s.mail_out
    assert not s.board.decide and warns == [] and recorded(s)
    assert [e["data"]["cat"] for e in s.ledger.feed() if e["type"] == "admin.action"].count("budget") == 1

@pytest.mark.parametrize("cost,warned", [(0.5, 0), (0.8, 0), (0.81, 1), (1.0, 1)])
def test_warn_past_80_percent_before_the_worker_runs(cost, warned):
    s, _me, warns = run(1.0, cost)
    kinds = [e["type"] for e in s.ledger.feed()]
    assert s.jobs["J1"].state == "done" and len(warns) == warned and recorded(s)
    assert not warned or kinds.index("budget.warn") < kinds.index("worker.started")

def test_the_next_job_sees_what_is_left():
    s, me, _ = run(1.0, 0.6)
    s.say(s.story["request"], me)
    assert s.jobs["J2"].state == "failed" and len(s.buzz_mock.log) == 1 and len(s.noca_mock.tasks) == 1
''')

B = "aurora_slice/browser_check.js"
sub(B, "const [url,token,mode,TEXT]=process.argv.slice(2);", "const [url,token,mode,TEXT,THEME,TONE]=process.argv.slice(2);")
sub(B, "const p=await c.newPage();", "if(THEME) await c.addInitScript(([t,o])=>{ localStorage.setItem('magnaos.theme',t); localStorage.setItem('magnaos.sigtone2',o); },[THEME,TONE]);\n const p=await c.newPage();")
sub(B, "await p.click('#enter'); await p.waitForTimeout(2500);", """await p.click('#enter'); await p.waitForTimeout(2500);
 /* sky: the mockup's own data-tod handler; light and dark follow it, or the Signature tone */
 if(TONE){ await p.evaluate(k=>{ const b=document.createElement('button'); b.dataset.tod=k; document.body.appendChild(b); b.click(); b.remove(); },TONE==='light'?'day':'night'); await p.waitForTimeout(2500); }""")
sub(B, """ const before=await state();
""", """ const before=await state();
 /* what the person sees: how bright the job's window really is on screen */
 let look=null;
 if(THEME){ const shot=(await p.locator('.win[data-id="work"]').screenshot()).toString('base64');
   look=await p.evaluate(async src=>{ const i=new Image(); i.src='data:image/png;base64,'+src; await i.decode(); const k=document.createElement('canvas'); k.width=64; k.height=64; const g=k.getContext('2d'); g.drawImage(i,0,0,64,64);
     const d=g.getImageData(0,0,64,64).data; let sum=0; for(let n=0;n<d.length;n+=4) sum+=.2126*d[n]+.7152*d[n+1]+.0722*d[n+2]; return {light:sum/4096,theme:localStorage.getItem('magnaos.theme'),signature:document.body.classList.contains('signature')}; },shot); }
 if(mode==='reject'){ await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800);
   await p.click('[data-slice-no="'+before.open[0]+'"]'); await p.waitForFunction(()=>OBS.events.some(e=>e.type==='job.cancelled'),null,{timeout:10000});
   const s=await state(); console.log(JSON.stringify({mode,job:s.job,sent:s.sent,open:s.open,chainOk:s.chain_ok,errors})); return b.close(); }
""")
sub(B, "console.log(JSON.stringify({mode,held,ended,obs,", "console.log(JSON.stringify({mode,look,held,ended,obs,")
T = "tests/test_l3.py"
sub(T, "def run(mode):", "def run(mode, *look):")
sub(T, 'story["request"]],', 'story["request"], *look],')
sub(T, '''def test_a_failed_check_shows_replan_in_the_interface():''', '''LOOKS = {"dark": ("signature", "dark"), "light": ("signature", "light"), "second Scape": ("ksa", "dark")}

@pytest.fixture(scope="module")
def looks():
    return {name: run("real", *look) for name, look in LOOKS.items()}

@pytest.mark.parametrize("name", LOOKS)
def test_the_interface_reacts_in_every_look(looks, name):
    out, o = looks[name], looks[name]["obs"]
    assert out["errors"] == [] and [e["type"] for e in o["events"]] == ORDER and out["look"]["theme"] == LOOKS[name][0]
    assert o["bell"] == 2 and out["held"]["card"] and out["job"]["state"] == "done"
    assert [g["win"] for g in o["glow"]] == ["work"] and "245,158,11" in o["glow"][0]["color"]
    assert [(s["win"], s["bar"]) for s in o["sweep"]] == [("work", False)]

def test_the_looks_really_differ(looks):
    seen = {n: looks[n]["look"] for n in LOOKS}
    assert seen["light"]["light"] > seen["dark"]["light"] + 60, seen
    assert seen["dark"]["signature"] and not seen["second Scape"]["signature"], seen

def test_reject_by_hand_in_the_interface_sends_nothing():
    out = run("reject")
    assert out["job"]["state"] == "cancelled" and out["sent"] == 0 and out["open"] == [] and out["errors"] == [] and out["chainOk"]

def test_a_failed_check_shows_replan_in_the_interface():''')
