import sys
from .flow import MOCKS
from .server import make

s = make(int(sys.argv[1]) if len(sys.argv) > 1 else 8765)
print("Mocked in this run:", *MOCKS, sep="\n  ")
print("Open http://127.0.0.1:%d/?noboot  then press Ctrl K and type a request." % s.server_port, flush=True)
s.serve_forever()
