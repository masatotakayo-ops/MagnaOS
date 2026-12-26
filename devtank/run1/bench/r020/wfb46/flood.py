"""Run inside the slice container: one Viewer keeps trying to approve one held item. What does it cost?"""
import json, os, subprocess, sys, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import call, clear, start

clear("plant")
job, item = start("plant")
led = "/data/plant/ledger.jsonl"
def health():
    t = time.time()
    rc = subprocess.run([sys.executable, "/app/deploy/staging/slice_service.py", "health"], capture_output=True).returncode
    return rc, round(time.time() - t, 2)
def size():
    with open(led, "rb") as f:
        data = f.read()
    return data.count(b"\n"), len(data)
e0, b0 = size()
print("before: entries=%d bytes=%d health(rc, s)=%s" % (e0, b0, health()), flush=True)
done, begin = 0, time.time()
for chunk in range(5):
    t, codes = time.time(), set()
    for _ in range(400):
        codes.add(call("/decide", "vic", {"id": item, "decision": "approve", "desktop": "plant"})[0])
    done += 400
    e, b = size()
    print("after %d refused tries: codes=%s %.1f a second, entries=%d, %.0f bytes each, health(rc, s)=%s"
          % (done, sorted(codes), 400 / (time.time() - t), e, (b - b0) / (e - e0), health()), flush=True)
    if time.time() - begin > 150:
        break
print("PROBE-END")
