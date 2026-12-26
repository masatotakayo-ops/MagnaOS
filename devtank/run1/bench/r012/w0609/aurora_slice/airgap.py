"""Air-gapped mode for the slice (setting sys.airgap). attach(slice) is the only entry point.

Two layers. The model gate is where the slice chooses a local or a cloud model. The backstop is a
Python audit hook that, while the setting is on, refuses outside sockets, names, URLs, ctypes, and
child processes in this process. Every refusal is a signed Ledger entry (admin.action, egress).

NOT a network control: C extensions, a connection opened before the switch, a raw socket to a local
proxy, and other processes (NOCA, Buzz, LiveKit) are not stopped here. Those need the host firewall."""
import ipaddress, sys, urllib.parse, weakref
from aurora_contracts import permissions as perm
from aurora_contracts.settings import Settings

CLOUD_HOST = "models.cloud.invalid"     # MOCK cloud model: a reserved name, nothing is ever sent
SYSTEM = perm.Principal("aurora", "Owner")
_guards, _hooked = weakref.WeakSet(), []

def local(host):
    """This machine only. Anything not understood is outside."""
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    if host in (None, "", "localhost"):
        return True
    try:
        return ipaddress.ip_address(host.split("%")[0]).is_loopback
    except (ValueError, AttributeError):
        return False

def _target(event, args):
    """The outside thing this audit event reaches for, or None."""
    if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
        a = args[1]                        # str or bytes is a Unix socket path, on this machine
        return str(a[0]) if isinstance(a, tuple) and not local(a[0]) else None
    if event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        return None if local(args[0]) else str(args[0])
    if event == "http.client.connect":
        return None if local(args[1]) else str(args[1])
    if event == "urllib.Request":          # checked by URL, so a local proxy does not hide the host
        h = urllib.parse.urlsplit(args[0]).hostname
        return None if local(h) else h
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.fork", "os.forkpty", "os.spawn",
                 "os.posix_spawn", "ctypes.dlopen", "ctypes.dlsym"):
        return event                       # a way around this hook
    return None

def _hook(event, args):
    if not event.startswith(("socket.", "http.", "urllib.", "subprocess.", "os.", "ctypes.")):
        return
    on = [g for g in list(_guards) if g.on()]
    target = _target(event, args) if on else None
    if target is not None:
        for g in on:
            g.refuse(target)
        raise perm.Refused("air-gapped mode: %s is refused" % target)

class AirGap:
    def __init__(self, slice_, label, cloud):
        self.ledger, self.label, self.cloud = slice_.ledger, label, cloud
        self.settings = Settings(self.ledger, {})
        self.local_calls, self.cloud_calls = 0, 0

    def on(self):
        return self.settings.get("sys.airgap", SYSTEM)

    def set(self, p, on):
        """Admin only, by the settings service's own rules."""
        was = self.on()
        self.settings.set("sys.airgap", p, on)
        if on != was:
            self.ledger.emit("airgap.on" if on else "airgap.off", p.id, "workspace", data={"src": "settings"})

    def refuse(self, target):
        self.ledger.emit("admin.action", "aurora", "workspace",
                         data={"cat": "egress", "act": "refused", "obj": target})

    def wants_cloud(self, desktop):
        g = lambda k: self.settings.get(k, SYSTEM, desktop if k.startswith("desk.") else None)
        return (g("desk.%s.cloud" % desktop) == "cloud" and g("sys.cloudgate")
                and g("models.cloud") == "Unclassified work only" and self.label == "open")

    def gate_model(self, local_model, desktop):
        def model(findings):
            if self.wants_cloud(desktop):
                if not self.on():
                    self.cloud_calls += 1
                    return self.cloud(findings)
                self.refuse(CLOUD_HOST)             # recorded, then the local model does the work
            self.local_calls += 1
            return local_model(findings)
        return model

def attach(slice_, label="internal", cloud=None, desktop="plant"):
    """Put a Slice under the air-gap setting. label is the classification of the source findings;
    only "open" work may ever go to a cloud model."""
    local_model = slice_.noca_mock.model
    guard = AirGap(slice_, label, cloud or local_model)     # default cloud stand-in: same template
    slice_.noca_mock.model = guard.gate_model(local_model, desktop)
    _guards.add(guard)
    if not _hooked:
        sys.addaudithook(_hook)
        _hooked.append(True)
    slice_.airgap = guard
    return guard

def main():
    """The manufacturing story, off then on, with the desktop set to cloud models and open findings."""
    from .core import Slice
    lena = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
    boss = perm.Principal("omar", "Owner")
    ok = True
    for label, on in (("internal", False), ("internal", True), ("open", False), ("open", True)):
        s = Slice()
        g = attach(s, label)
        if label == "open":
            g.settings.set("desk.plant.cloud", boss, "cloud", "plant")
        g.set(boss, on)
        job = s.ask("Send the Line 3 findings to Plant leads", lena)
        while s.decide:
            s.approve(next(iter(s.decide)), lena)
        refused = [e["data"]["obj"] for e in s.ledger.events if e["data"].get("cat") == "egress"]
        print("findings=%-8s airgap=%-3s job=%s sent=%d local_model=%d cloud_model=%d refused=%s "
              "ledger=%d verifies=%s" % (label, "on" if on else "off", job.state, len(s.buzz_mock.log),
              g.local_calls, g.cloud_calls, refused, len(s.ledger.events), s.ledger.check(s.ledger.head())))
        ok = ok and job.state == "done"
    print("MOCKED cloud model (%s), local model, NOCA worker, Buzz relay" % CLOUD_HOST)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
