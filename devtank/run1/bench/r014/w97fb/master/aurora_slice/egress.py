"""Air-gapped mode. While an engine operation runs with sys.airgap on, any attempt by this Python
process to reach a host other than this machine, or to start another program, is refused and recorded.
An audit hook sees UDP and spawn calls that patching socket.connect misses (E0066's referee).
It does not see native code or other processes: a real server also needs a firewall."""
import contextlib, ipaddress, sys, threading
from aurora_contracts import permissions as perm

_here = threading.local()
NET = {"socket.connect": 1, "socket.sendto": 1, "socket.sendmsg": 1, "socket.getaddrinfo": 0,
       "socket.gethostbyname": 0}
SPAWN = ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork", "os.forkpty",
         "ctypes.dlopen", "ctypes.dlsym")        # native code would pass the fence unseen (E0070)

def local(host):
    if host in (None, "", "localhost"):
        return True
    try:
        return ipaddress.ip_address(str(host).split("%")[0]).is_loopback
    except ValueError:
        return False

def _hook(event, args):
    refused = getattr(_here, "refused", None)
    if refused is None:
        return
    if event in NET:
        target = args[NET[event]]
        if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
            if not isinstance(target, tuple):
                return                      # a local (unix) socket
            target = target[0]
        if local(target):
            return
    elif event in SPAWN:
        target = event
    else:
        return
    _here.refused = None                    # recording must not trip the hook again
    try:
        refused(str(target))
    finally:
        _here.refused = refused
    raise perm.Refused("air-gapped: %s is outside this server" % target)

sys.addaudithook(_hook)

@contextlib.contextmanager
def fence(on, refused):
    before = getattr(_here, "refused", None)
    _here.refused = refused if on else before
    try:
        yield
    finally:
        _here.refused = before
