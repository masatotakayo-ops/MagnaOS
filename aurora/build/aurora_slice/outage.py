"""Which services of the stack do not answer right now, for the notice Decide shows.

Each service is asked on its own thread, so a hung one never slows a screen or another probe. A service is
down after two failed asks in a row, or when its ask has not come back for STALE seconds (a name lookup
has no timeout of its own). One good answer clears it. A probe only asks; it sends no words of a person."""
import http.client, threading, time, urllib.error, urllib.parse, urllib.request
from aurora_slice import egress

EVERY, TIMEOUT, FAILS, STALE = 2.0, 4.0, 2, 12.0

TEXT = {
    "buzz": ("Buzz", "Groups, messages, and sends to a group do not work until it is back. "
                     "Decide on items that need Buzz after it returns."),
    "livekit": ("LiveKit", "Meetings cannot be started or joined until it is back."),
    "model": ("The model service", "Questions to AURORA fail until it is back."),
    "keycloak": ("Keycloak", "New sign-ins and renewed sign-ins fail until it is back."),
}

def http_probe(url):
    """Any answer below 500 means the service is there; no answer, or a server error, means it is not."""
    def probe():
        host = urllib.parse.urlsplit(url).hostname
        if egress.now_on() and not egress.inside(host):
            # air-gapped: not reachable, and not tried, so no refusal fills the Ledger every few seconds
            raise ConnectionError("air-gapped")
        try:
            with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
                r.read(1)
        except urllib.error.HTTPError as e:
            if e.code >= 500:
                raise ConnectionError(e.code)
        except http.client.HTTPException as e:
            raise ConnectionError(e)
    return probe

class Watch:
    def __init__(self, probes, clock=time.time):
        self.probes, self.clock, self.lock = probes, clock, threading.Lock()
        self.state = {n: {"fails": 0, "since": None, "asked": None} for n in probes}

    def ask(self, name):
        """One probe of one service."""
        s = self.state[name]
        with self.lock:
            s["asked"] = self.clock()
        try:
            self.probes[name]()
            good = True
        except Exception:                # whatever went wrong, the service did not answer
            good = False
        with self.lock:
            asked, s["asked"] = s["asked"], None
            if good:
                s["fails"], s["since"] = 0, None
            else:
                s["fails"] += 1
                s["since"] = s["since"] or asked

    def down(self):
        """The notices to show: one for each service that is not answering, and none for the others."""
        out, now = [], self.clock()
        with self.lock:
            for name, s in sorted(self.state.items()):
                hung = s["asked"] is not None and now - s["asked"] > STALE
                if s["fails"] >= FAILS or hung:
                    title, body = TEXT[name]
                    out.append({"service": name, "title": title + " cannot be reached", "body": body,
                                "since": int(s["since"] or s["asked"])})
        return out

    def start(self):
        def loop(name):
            while True:
                self.ask(name)
                time.sleep(EVERY)
        for name in self.probes:
            threading.Thread(target=loop, args=(name,), daemon=True, name="probe-" + name).start()
        return self
