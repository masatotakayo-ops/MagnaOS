# Runs Freefall's own routine recorder: can it keep a normal data-entry task?
import sys
sys.dont_write_bytecode=True
B = sys.argv[1] if len(sys.argv)>1 else "/tmp/claude-0/s/810509977660/bench"
sys.path.insert(0,B+"/freefall/src")
from freefall.tasks.routines import Recording
from freefall.commands import Command
btn={"role":"AXButton","name":"Save","window":"Orders"}
def run(label,cmds):
    r=Recording("file the order for Acme","Orders")
    for v,a in cmds: r.acknowledge(Command(v,a,v),btn)
    print(f"{label:28} eligible={r.eligible} steps_kept={len(r.steps)}")
click=("click",{"x":1,"y":1,"button":"left","count":1})
run("click only",[click])
run("click, type text, click",[click,("type",{"text":"Acme 500 units"}),click])
