"""CONTROL on the unchanged base (E0065): switch sys.airgap on, then try to get out."""
import os, socket, subprocess, sys
from aurora_contracts import permissions as perm
from aurora_contracts.settings import Settings
from aurora_slice import mocks
from aurora_slice.core import Slice
calls = []
def cloud(f):
    calls.append("cloud")
    return mocks.template_model(f)
s = Slice(noca=mocks.MockNoca(model=cloud))
boss = perm.Principal("omar", "Owner")
Settings(s.ledger, {}).set("sys.airgap", boss, True)
lena = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
job = s.ask("Send the Line 3 findings to Plant leads", lena)
while s.decide:
    s.approve(next(iter(s.decide)), lena)
k = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
print("BASE airgap=on job=%s cloud_model_calls=%d udp_bytes_sent_outside=%d child_exit=%d refusals_in_ledger=%d"
      % (job.state, len(calls), k.sendto(b"x", ("192.0.2.1", 9)), subprocess.run(["true"]).returncode,
         sum(e["data"].get("act") == "refused" for e in s.ledger.events)))
