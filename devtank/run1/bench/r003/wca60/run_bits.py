"""Runtime probes: cut std-only logic verbatim from the clone, compile it with rustc, drive it against temp dirs and
mock commands, count effects. No crates, no daemon. Only the macros and structs around the cut code are stand-ins."""
import os, shutil, subprocess, tempfile, pathlib, re, json
from rs import *
W = pathlib.Path(tempfile.mkdtemp(prefix='wca60-'))
C, D = AV/'cloudd/src', AV/'agentd/src'
def rust(name, code, env=None):
    (W/(name+'.rs')).write_text('#![allow(dead_code,unused)]\n'+code)
    subprocess.run(['rustc','--edition','2021','-o',str(W/name),str(W/(name+'.rs'))], check=True)
    return subprocess.run([str(W/name)], check=True, capture_output=True, text=True, env={**os.environ, **(env or {})}).stdout
def mock(d, name, body):
    d.mkdir(parents=True, exist_ok=True); f = d/name; f.write_text('#!/bin/sh\n'+body+'\n'); f.chmod(0o755)

# 1 files: the real safe_join, then the same std::fs calls file_write makes on a host root (files.rs:192-196)
(W/'root').mkdir(); (W/'outside').mkdir()
os.symlink(W/'outside/existing', W/'root/live'); (W/'outside/existing').write_text('keep')
os.symlink(W/'outside/new-file', W/'root/dangling')
sj = fn(C/'files.rs', 'safe_join'); wl, wt = fn(C/'files.rs', 'file_write')
blk = wt[wt.index('RootKind::Host(base) => {'):wt.index('RootKind::Instance(')]
body = blk.split('{',1)[1].rsplit('}',1)[0]; hw = (wl + wt[:wt.index('RootKind::Host(base)')].count('\n'),)
out = rust('files', f'''use std::path::{{Component, Path, PathBuf}};
type Result<T> = std::result::Result<T, String>;
macro_rules! bail {{ ($m:expr) => {{ return Err($m.to_string()) }} }}
{sj[1]}
fn host_write(base: PathBuf, rel: &str, content: &[u8]) -> std::result::Result<(), Box<dyn std::error::Error>> {{
{body}
  Ok(())
}}
fn main() {{
  for rel in ["ok.txt", "a/b.txt", "../outside/x", "a/../../outside/x", "/etc/passwd-probe/..", "live", "dangling"] {{
    let r = host_write(PathBuf::from("{W}/root"), rel, b"PROBE");
    println!("{{rel}}\\t{{}}", if r.is_ok() {{ "written" }} else {{ "refused" }});
  }}
}}''')
escaped = [p.name for p in (W/'outside').iterdir() if p.read_text()=='PROBE']
print('== files: safe_join files.rs:%d + host write files.rs:%d, run here' % (sj[0], hw[0])); print(out.strip())
print('files written OUTSIDE the root: %d %s' % (len(escaped), escaped))

# 2 mcp: the real script_for and sh build the rollout script; mock engine CLIs record what reaches them
sf, shf = fn(D/'mcp.rs','script_for'), fn(D/'mcp.rs','sh')
st = item(D/'mcp.rs', r'^pub struct McpServer')[1]; st = re.sub(r'#\[serde[^\]]*\]\s*','',st)
out = rust('mcp', f'''use std::collections::HashMap;
#[derive(Clone, Default)] {st}
{shf[1]}
{sf[1]}
fn main() {{
  let s = McpServer {{ name: "echo".into(), transport: "stdio".into(), command: "npx".into(), args: vec!["-y".into(), "a b; touch {W}/pwned".into()], ..Default::default() }};
  let h = McpServer {{ name: "ctx".into(), transport: "http".into(), url: "https://mcp.example.com/mcp".into(), ..Default::default() }};
  for e in ["claude","codex","gemini"] {{ std::fs::write(format!("{W}/{{e}}.sh"), script_for(e, &["old".to_string()], &[s.clone(), h.clone()]).unwrap()).unwrap(); }}
}}''')
for e in ['claude','codex','gemini']:
    mock(W/'bin', e, f'echo "{e} $*" >> {W}/mcp.log')
    subprocess.run(['bash', str(W/(e+'.sh'))], check=True, env={**os.environ,'PATH':f'{W}/bin:'+os.environ['PATH']})
log = (W/'mcp.log').read_text().splitlines()
print('== mcp: script_for mcp.rs:%d run here with mock claude, codex, gemini' % sf[0])
print('calls %d: add %d, remove %d; injected argument executed: %s' % (len(log), sum(' mcp add ' in l for l in log), sum(' mcp remove' in l for l in log), (W/'pwned').exists()))

# 3 updates: the real restart script (watchdog) from schedule_restart, new binary never answers
sr = fn(C/'updates.rs','schedule_restart')
chunk = sr[1][sr[1].index('let mut script'):sr[1].index('detached_shell(&script)')]
def watchdog(answers):
    d = W/('up%d'%answers); d.mkdir()
    (d/'cloudd').write_text('NEW'); (d/'cloudd.prev').write_text('OLD')
    mock(d/'bin','systemctl', f'echo "$*" >> {d}/systemctl.log'); mock(d/'bin','sleep','exit 0'); mock(d/'bin','curl', 'exit %d' % (0 if answers else 7))
    rust('wd%d'%answers, f'''fn main() {{ let (log, bin, probe) = ("{d}/restart.log", "{d}/cloudd", "http://127.0.0.1:7100/api/status"); let watchdog = true;
{chunk}
std::fs::write("{d}/restart.sh", script).unwrap(); }}''')
    subprocess.run(['/bin/sh', str(d/'restart.sh')], env={**os.environ,'PATH':f'{d}/bin:'+os.environ['PATH']})
    return (d/'cloudd').read_text(), len((d/'systemctl.log').read_text().splitlines())
print('== updates: watchdog script from updates.rs:%d run here with mock systemctl, curl, sleep' % sr[0])
for a in (0,1): print('new core answers=%d -> binary after: %s, systemctl restarts: %d' % ((a,)+watchdog(a)))
ap, rb = fn(C/'updates.rs','apply_update'), fn(C/'updates.rs','rollback_update')
print('store manifests copied by apply_update: %d; restored by rollback_update: %d' % (ap[1].count('copy_store('), rb[1].count('store_dir')+rb[1].count('copy_store(')))
print('signature verification words in updates.rs: %d' % len(grepn(C/'updates.rs', r'(?i)ed25519|minisign|cosign|verify_strict|verify_signature|gpg')))

# 4 backups: the real retention rule
pp = fn(C/'backup.rs','prune_plan'); ds = item(C/'backup.rs', r'^pub const DATASETS[^{]*&\[') 
dsl = [l for l in src(C/'backup.rs').splitlines() if l.startswith('pub const DATASETS')][0]
keep = [l for l in src(C/'backup.rs').splitlines() if re.match(r'(pub )?const PRE_KEEP', l)][0]
out = rust('prune', f'''{dsl}
{keep}
struct SnapshotInfo {{ dataset: String, name: String, kind: String, created: i64 }}
struct BackupConfig {{ hourly: u32, daily: u32, weekly: u32 }}
{pp[1]}
fn main() {{
  let mut v = vec![];
  for ds in DATASETS {{ for k in ["hourly","daily","weekly","pre","manual"] {{ for i in 0..30 {{ v.push(SnapshotInfo {{ dataset: ds.to_string(), name: format!("{{k}}-{{i}}"), kind: k.to_string(), created: i }}); }} }} }}
  let p = prune_plan(&v, &BackupConfig {{ hourly: 24, daily: 7, weekly: 4 }});
  println!("snapshots {{}} pruned {{}} manual pruned {{}} newest hourly pruned {{}}", v.len(), p.len(), p.iter().filter(|x| x.1.starts_with("manual")).count(), p.iter().filter(|x| x.1=="hourly-29").count());
}}''')
print('== backups: prune_plan backup.rs:%d run here' % pp[0]); print(out.strip())
shutil.rmtree(W)

# 5 wall: what the adopted wall can show per worker
N = pathlib.Path(B/'NOCA/internal/vmdashboard')
vv = item(N/'types.go', r'^type VMView struct'); f = re.findall(r'json:"(\w+)"', vv[1])
js = src(N/'assets/app.js')
print('== wall: VMView types.go:%d fields %d %s' % (vv[0], len(f), f))
print('agent, task, run, step, or approval fields: %d' % sum(bool(re.search('agent|task|run|step|approv', x, re.I)) for x in f))
print('wall script mentions of agent|task|approve|pause: %d; API paths it calls: %s' % (len(re.findall(r'(?i)agent|task|approve|pause', js)), sorted(set(re.findall(r'/api/[a-z-]+', js)))))
h = fn  # handler source of the list
print('list source: s.store.List at server.go:%s (registered VMs only)' % grepn(N/'server.go', r's\.store\.List\(\)'))
