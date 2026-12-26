"""The real Buzz relay behind the Buzz adapter's transport: signs each event (BIP-340, standard
library only) and calls the relay's HTTP bridge with NIP-98 auth. Same shape as mocks.MockBuzz.
Keys are derived from one server secret, so nothing is stored. Pure Python signing is not constant
time: staging only."""
import base64, hashlib, hmac, json, os, time, urllib.error, urllib.request, uuid

P = 2 ** 256 - 2 ** 32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
SERVICE = "aurora-service"

def _add(a, b):
    if a is None or b is None:
        return a or b
    if a[0] == b[0] and a[1] != b[1]:
        return None
    m = (3 * a[0] * a[0] * pow(2 * a[1], -1, P) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, P)) % P
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P

def _mul(k, pt=G):
    out = None
    while k:
        if k & 1:
            out = _add(out, pt)
        pt, k = _add(pt, pt), k >> 1
    return out

def _b(i):
    return i.to_bytes(32, "big")

def _hash(tag, data):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + data).digest()

def public_key(secret):
    return _b(_mul(secret)[0]).hex()

def sign(secret, msg, aux=None):
    pub = _mul(secret)
    d = secret if pub[1] % 2 == 0 else N - secret
    t = _b(d ^ int.from_bytes(_hash("BIP0340/aux", aux or os.urandom(32)), "big"))
    k = int.from_bytes(_hash("BIP0340/nonce", t + _b(pub[0]) + msg), "big") % N
    r = _mul(k)
    k = k if r[1] % 2 == 0 else N - k
    e = int.from_bytes(_hash("BIP0340/challenge", _b(r[0]) + _b(pub[0]) + msg), "big") % N
    return _b(r[0]) + _b((k + e * d) % N)

def channel_uuid(name):
    """The relay names a channel by UUID; the slice names it 'plant-leads'."""
    try:
        return str(uuid.UUID(name))
    except ValueError:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "aurora-group:" + name))

class RelayBuzz:
    def __init__(self, url, secret):
        if len(secret) < 32:
            raise ValueError("the Buzz key secret must be at least 32 characters")
        self.url, self.secret = url.rstrip("/"), secret.encode()
        self.log, self.down, self.file, self.names = [], False, None, {}

    def key(self, who):
        k = int.from_bytes(hmac.new(self.secret, who.encode(), hashlib.sha256).digest(), "big") % (N - 1) + 1
        return k

    def pubkey(self, who):
        pub = public_key(self.key(who))
        self.names[pub] = who
        return pub

    def keep(self, world):
        self.file = os.path.join(world, "buzz.json")
        if os.path.exists(self.file):
            with open(self.file) as f:
                self.log = json.load(f)

    def event(self, who, kind, tags, content):
        pub, now = self.pubkey(who), int(time.time())
        raw = json.dumps([0, pub, now, kind, tags, content], separators=(",", ":"), ensure_ascii=False)
        eid = hashlib.sha256(raw.encode()).digest()
        return {"id": eid.hex(), "pubkey": pub, "created_at": now, "kind": kind, "tags": tags,
                "content": content, "sig": sign(self.key(who), eid).hex()}

    def http(self, who, path, payload):
        body = json.dumps(payload).encode()
        proof = self.event(who, 27235, [["u", self.url + path], ["method", "POST"],
                                        ["payload", hashlib.sha256(body).hexdigest()],
                                        ["nonce", os.urandom(8).hex()]], "")
        req = urllib.request.Request(self.url + path, body, {
            "Content-Type": "application/json",
            "Authorization": "Nostr " + base64.b64encode(json.dumps(proof).encode()).decode()})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except urllib.error.URLError as e:
            raise ConnectionError("Buzz relay not reached: %s" % e.reason)

    def publish(self, who, event):
        code, out = self.http(who, "/events", event)
        if code != 200 or not out.get("accepted"):
            raise ConnectionError("Buzz refused the event: %s %s" % (code, out))
        return out

    def as_signer(self, principal):
        def transport(req):
            if "query" in req:
                name = req["query"][0]["#h"][0]
                code, out = self.http(principal, "/query", [{"kinds": [9], "#h": [channel_uuid(name)], "limit": 500}])
                if code != 200:
                    raise ConnectionError("Buzz refused the read: %s %s" % (code, out))
                # the slice knows principals by name: give back the name and its own channel name
                return [dict(e, pubkey=self.names.get(e["pubkey"], e["pubkey"]),
                             tags=[["h", name] if t[0] == "h" else t for t in e["tags"]])
                        for e in sorted(out, key=lambda e: e["created_at"])]
            who = req.get("signer", principal)
            tags = [["h", channel_uuid(t[1])] if t[0] == "h" else
                    ["p", self.pubkey(SERVICE)] + t[2:] if t[:2] == ["p", SERVICE] else t for t in req["tags"]]
            out = self.publish(who, self.event(who, req["kind"], tags, req["content"]))
            if req["kind"] == 9:
                self.log.append({"id": out["event_id"], "tags": req["tags"], "content": req["content"]})
                if self.file:
                    with open(self.file, "w") as f:
                        json.dump(self.log, f)
            return {"ok": True, "id": out["event_id"]}
        return transport

    def provision(self, name, owner, members, title):
        """Staging set-up of a group the story already names: a private stream, the service as admin,
        then each agent as a bot. Does nothing if the owner can already add to it."""
        h = ["h", channel_uuid(name)]
        code, out = self.http(owner, "/events", self.event(owner, 9007, [
            h, ["name", title], ["channel_type", "stream"], ["visibility", "private"]], ""))
        if code != 200 and "exist" not in str(out) and "duplicate" not in str(out):
            raise ConnectionError("cannot create the group: %s %s" % (code, out))
        self.publish(owner, self.event(owner, 9000, [h, ["p", self.pubkey(SERVICE)], ["role", "admin"]], ""))
        for m in members:
            self.publish(SERVICE, self.event(SERVICE, 9000, [h, ["p", self.pubkey(m)], ["role", "bot"]], ""))
