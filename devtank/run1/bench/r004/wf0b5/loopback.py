# Extracts Freefall's verbatim loopback_addr, compiles it with rustc, and asks it about each URL.
import re,subprocess,sys,os,pathlib
B='/tmp/claude-0/s/810509977660/bench/freefall/clients/'
src=open(B+'core/src/transport.rs').read()
i=src.index('pub fn loopback_addr'); d=0
for j in range(src.index('{\n',i),len(src)):
    d+={'{':1,'}':-1}.get(src[j],0)
    if d==0: break
fn=src[i:j+1]
if '--plant' in sys.argv: fn=fn.replace('if !addrs.iter().all','if false && !addrs.iter().all')
sp=re.search(r'SESSION_PATH: &str = "[^"]+";',open(B+'protocol/src/lib.rs').read()).group(0)
rs=('use std::net::{SocketAddr,ToSocketAddrs};\nconst '+sp+'\n'+fn+
    '\nfn main(){for u in std::env::args().skip(1){match loopback_addr(&u){Ok(_)=>println!("ACCEPT {u}"),Err(e)=>println!("REFUSE {u}: {e}")}}}\n')
os.makedirs('out',exist_ok=True); pathlib.Path('out/loopback.rs').write_text(rs)
subprocess.run(['rustc','--edition','2021','-A','warnings','-o','out/loopback','out/loopback.rs'],check=True)
subprocess.run(['out/loopback']+[a for a in sys.argv[1:] if a!='--plant'],check=True)
