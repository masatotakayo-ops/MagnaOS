"""Air-gapped mode. One rule for every outgoing connection this Python process makes: while air-gapped,
only this machine and the stack's own services (AURORA_INSIDE, by name) may be reached. The setting is
read at the moment of each connection and name lookup, in every thread, so a client written tomorrow is
covered without knowing about it. Every refusal is recorded in a Ledger.

Inside an engine operation (fence) starting a program or loading native code is refused too.
An audit hook sees UDP and spawn calls that patching socket.connect misses (E0066's referee).
It does not see native code or other processes: a real server also needs a firewall."""
import contextlib, ipaddress, json, os, socket, sys, threading, urllib.error, urllib.request
from aurora_contracts import permissions as perm

_here = threading.local()
_process = None          # (is air-gap on now, record a refused target), set once by the service
NET = {"socket.connect": 1, "socket.sendto": 1, "socket.sendmsg": 1, "socket.getaddrinfo": 0,
       "socket.gethostbyname": 0}
SPAWN = ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork", "os.forkpty",
         "ctypes.dlopen", "ctypes.dlsym")        # native code would pass the fence unseen (E0070)
HEADER = "X-Aurora-Air-Gapped"

def _ip(host):
    try:
        return ipaddress.ip_address(str(host).split("%")[0])
    except ValueError:
        return None

def local(host):
    if host in (None, "", "localhost"):
        return True
    ip = _ip(host)
    return bool(ip and (ip.is_loopback or ip.is_unspecified))

def inside(host):
    """This machine, a named service of the stack, or an address such a name has right now."""
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    if local(host):
        return True
    names = [n.strip() for n in os.environ.get("AURORA_INSIDE", "").split(",") if n.strip()]
    if host in names:
        return True
    if _ip(host) is None:
        return False
    for name in names:
        try:
            if any(a[4][0] == host for a in socket.getaddrinfo(name, None)):
                return True
        except OSError:
            pass                             # a name that does not resolve adds no address
    return False

def guard(airgapped, record):
    """The process-wide rule. airgapped() reads the one holder each time it is called."""
    global _process
    _process = (airgapped, record)

def now_on():
    """Air-gapped right now, for this thread. A setting that cannot be read counts as on."""
    if getattr(_here, "refused", None) is not None:
        return True
    if _process is None:
        return False
    try:
        return bool(_process[0]())
    except Exception:
        return True

def record(target):
    """Write one refusal where this thread's refusals go."""
    write = getattr(_here, "refused", None) or (_process and _process[1])
    if write:
        busy, _here.busy = getattr(_here, "busy", False), True
        try:
            write(str(target))
        finally:
            _here.busy = busy

def _refusal(target):
    record(target)
    return perm.Refused("air-gapped: %s is outside this server" % target)

def _hook(event, args):
    if getattr(_here, "busy", False):
        return
    fenced = getattr(_here, "refused", None) is not None
    if event in NET:
        if not fenced and _process is None:
            return
        _here.busy = True                    # reading the setting and resolving must not trip the hook
        try:
            if not now_on():
                return
            target = args[NET[event]]
            if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
                if not isinstance(target, tuple):
                    return                   # a local (unix) socket
                target = target[0]
            elif _ip(target) is not None:
                return                       # a literal address is looked up nowhere; connect decides
            if inside(target):
                return
        finally:
            _here.busy = False
    elif event in SPAWN and fenced:
        target = event
    else:
        return
    raise _refusal(target)

sys.addaudithook(_hook)

@contextlib.contextmanager
def fence(on, refused):
    before = getattr(_here, "refused", None)
    _here.refused = refused if on else before
    try:
        yield
    finally:
        _here.refused = before

def urlopen(url, data=None, timeout=30):
    """For the model service, which forwards in a process of its own: each request carries the mode as
    it is now. Its 451 names an address it refused to forward to, and that is recorded here."""
    req = urllib.request.Request(url, data, {"Content-Type": "application/json", HEADER: "on" if now_on() else "off"})
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        if e.code != 451:
            raise
        raise _refusal(str(json.load(e).get("outside"))[:200])
