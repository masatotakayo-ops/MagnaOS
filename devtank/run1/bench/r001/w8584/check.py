import os, platform, re, shutil, subprocess, sys
sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rows import ROWS, ABSENT
B = sys.argv[1] if len(sys.argv)>1 else "/tmp/claude-0/s/810509977660/bench"
for d in sorted(os.listdir(B)):
    h=subprocess.run(["git","-C",f"{B}/{d}","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip()
    print("CLONE",d,h)
env={"kvm":os.path.exists("/dev/kvm"),"incus":bool(shutil.which("incus")),"multipass":bool(shutil.which("multipass")),
     "zfs":bool(shutil.which("zfs")),"systemd":os.path.isdir("/run/systemd/system"),
     "docker_daemon":os.path.exists("/var/run/docker.sock"),"gpu":bool(shutil.which("nvidia-smi")),"macos":platform.system()=="Darwin"}
print("ENV present:",env)
bad=0; n={}
for fid,(cls,cites,why) in ROWS.items():
    n[cls]=n.get(cls,0)+1
    for f,line,text in cites:
        L=open(f"{B}/{f}",encoding="utf-8",errors="ignore").read().splitlines()
        ok = line<=len(L) and text in L[line-1]
        bad+=not ok
        print(f"{'OK ' if ok else 'BAD'} {cls:8} {fid:12} {f}:{line}  {L[line-1].strip()[:90] if line<=len(L) else ''}")
    if cls=="NRH":
        need=why.split(" (")[0].split(",")
        blocked=all(not env[k] for k in need); bad+=not blocked
        print(f"    {fid}: blocked here={blocked}; needs {why}")
    else:
        print(f"    {fid}: {why}")
for fid,rx in ABSENT.items():
    r=subprocess.run(["grep","-rIlE",rx,B,"--include=*.rs","--include=*.go","--include=*.py","--include=*.ts","--include=*.swift","--include=*.svelte","--exclude-dir=node_modules","--exclude-dir=.git","--exclude-dir=third_party"],capture_output=True,text=True)
    hits=r.stdout.split()
    print(f"ABSENCE {fid}: {len(hits)} files match", [h.replace(B+'/','') for h in hits[:5]])
    bad+=len(hits)>0
print("COUNTS",n,"FAILED_CHECKS",bad)
