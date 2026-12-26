import sys
from .flow import MOCKS
from .mockrealm import token, verify
from .server import make

s = make(int(sys.argv[1]) if len(sys.argv) > 1 else 8765, verify=verify)
print("Mocked in this run:", *MOCKS, sep="\n  ")
print("Open http://127.0.0.1:%d/?noboot with the header below on every request." % s.server_port)
print("Authorization: Bearer " + token("olga", "Member"), flush=True)
s.serve_forever()
