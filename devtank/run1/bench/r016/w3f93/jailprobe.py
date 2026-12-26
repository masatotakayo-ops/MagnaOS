"""Runs the master's own jail (hands.run) where it stands; inside it, tries to write a file and to reach out."""
import sys
sys.path.insert(0, "/m")
from aurora_slice import hands
CODE = """
import socket
for name, act in (("write", lambda: open("/tmp/x", "w")), ("net", lambda: socket.create_connection(("1.1.1.1", 80), 2))):
    try:
        act(); print("SAY %s=ALLOWED" % name)
    except OSError:
        print("SAY %s=blocked" % name)
"""
try:
    _, said = hands.run(None, "J1", CODE)
    print("JAIL ok", " ".join(said.split()))
except Exception as e:
    print("JAIL refused:", e)
