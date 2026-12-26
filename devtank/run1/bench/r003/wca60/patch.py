"""Copy the leading master, replace the rows this work changes, fix the two counts. Writes bench/r002/wf2fd/MASTER.md here."""
import pathlib, re
here = pathlib.Path(__file__).parent; run = here.parents[2]
t = (run/'bench/r002/wf2fd/MASTER.md').read_text()
P = 'bench/r003/wca60/out/'
def row(i, status, comp, iface, ev, note):
    global t
    t, n = re.subn(r'^\| %s \|.*$' % i, lambda m: '| %s | %s | %s | %s | %s | %s |' % (i, status, comp, iface, ev, note), t, flags=re.M)
    assert n == 1, i
A = 'AgentVerse-OS/'
row('files','covered','AgentVerse','/api/files/{root}/list, upload; project fs', P+'chains.txt; '+P+'run_bits.txt; '+A+'cloudd/src/api.rs:274; '+A+'cloudd/src/api.rs:277; '+A+'cloudd/src/api.rs:186; '+A+'cloudd/src/files.rs:62; '+A+'cloudd/src/files.rs:191',
    'Host path check and write run here: five bad paths refused, but a dangling symlink inside a root let a write create a file OUTSIDE it (files.rs:74-84; cloudd.service sets no User=). Fix upstream or AURORA blocks symlinked targets. not run here: each project root needs an Incus container.')
row('vscode','partial','AgentVerse workspace template (Coder code-server module) + AURORA offline bundle','Coder module', P+'chains.txt; '+A+'templates/incus/main.tf:207; '+A+'templates/incus/main.tf:214; '+A+'store/code-server/compose.yaml',
    'The clone holds only a module declaration: registry.coder.com source, floating version ~> 1.0, extensions fetched at start, and without internet it does not come up. Missing: a pinned offline copy of the module, code-server, and extensions. The Store app code-server (image 4.145.2) runs on the host, not in a project.')
row('wall','partial','NOCA VM dashboard + AURORA wall service','GET /api/vms; NOCA task store; GET /agents/api/runs', P+'run_bits.txt; NOCA/internal/vmdashboard/types.go:25; NOCA/internal/vmdashboard/server.go:197; NOCA/internal/vmdashboard/server.go:258; '+A+'agents/src/main.rs:134',
    'The NOCA view lists registered VMs with 6 fields, none for agent, task, run, step, or approval, and listens on loopback only. Missing: the AURORA wall service joining VMs, NOCA tasks, and AgentVerse runs for all workers. Screens not run here: needs running target VMs (KVM).')
row('updates','covered','AgentVerse updates','/api/updates/apply, rollback', P+'chains.txt; '+P+'run_bits.txt; '+A+'cloudd/src/api.rs:292; '+A+'cloudd/src/api.rs:293; '+A+'cloudd/src/updates.rs:550; '+A+'cloudd/src/updates.rs:605',
    'Watchdog script run here with mock systemctl and curl: an unanswering core goes back to the old binary. Rollback does not restore Store manifests, and no package signature is checked (sha256 from its own manifest only). not run here: needs systemd units on a server install.')
for i, ev in (('projects','cloudd/src/service.rs:239'),('terminal','agentd/src/pty.rs:73'),('mcp','agentd/src/mcp.rs:107'),('flows','agents/src/routines.rs:568'),('backups','cloudd/src/backup.rs:155')):
    t = re.sub(r'^(\| %s \|(?:[^|]*\|){3}) ' % i, lambda m: m.group(1)+' '+P+'chains.txt; '+A+ev+'; ', t, flags=re.M)
for a, b in (('Result: 13 covered, 27 partial, 15 missing','Result: 11 covered, 29 partial, 15 missing'),):
    assert a in t; t = t.replace(a, b)
(here/'bench/r002/wf2fd/MASTER.md').write_text(t)
