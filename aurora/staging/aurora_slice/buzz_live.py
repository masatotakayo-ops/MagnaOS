"""A signing transport to a real Buzz relay, over its HTTP bridge (POST /events and /query).
Drop-in for mocks.MockBuzz: same .log, .keep, and .as_signer. Standard library only.

Events are signed with BIP-340 Schnorr in plain Python. It is NOT constant time: the server build
signs in a separate process with a vetted library. Keys come from one secret seed, one per signer
and per namespace, so an agent on Plant and the same agent on Finance are two Buzz identities."""
import base64, hashlib, http.client, json, os, secrets, time, urllib.error, urllib.request, uuid

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
SERVICE = "aurora-service"

def _add(a, b):
    if a is None or b is None:
        return a or b
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    m = (3 * a[0] * a[0] * pow(2 * a[1], -1, P) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, P)) % P
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P

def _mul(p, k):
    out = None
    while k:
        if k & 1:
            out = _add(out, p)
        p, k = _add(p, p), k >> 1
    return out

def _tagged(tag, data):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + data).digest()

def _b(n):
    return n.to_bytes(32, "big")

def public(secret):
    return _b(_mul(G, int.from_bytes(secret, "big") % N)[0]).hex()

def sign(secret, msg, aux=None):
    d = int.from_bytes(secret, "big") % N
    pt = _mul(G, d)
    d = d if pt[1] % 2 == 0 else N - d
    t = _b(d ^ int.from_bytes(_tagged("BIP0340/aux", aux or secrets.token_bytes(32)), "big"))
    k = int.from_bytes(_tagged("BIP0340/nonce", t + _b(pt[0]) + msg), "big") % N
    r = _mul(G, k)
    k = k if r[1] % 2 == 0 else N - k
    e = int.from_bytes(_tagged("BIP0340/challenge", _b(r[0]) + _b(pt[0]) + msg), "big") % N
    return (_b(r[0]) + _b((k + e * d) % N)).hex()

def event(secret, kind, tags, content, now=None):
    pub, at = public(secret), int(now or time.time())
    body = json.dumps([0, pub, at, kind, tags, content], separators=(",", ":"), ensure_ascii=False).encode()
    i = hashlib.sha256(body).digest()
    return {"id": i.hex(), "pubkey": pub, "created_at": at, "kind": kind, "tags": tags, "content": content,
            "sig": sign(secret, i)}

class LiveBuzz:
    def __init__(self, url=None, seed=None, namespace=""):
        self.url = (url or os.environ["AURORA_BUZZ_URL"]).rstrip("/")
        self.seed = (seed or os.environ["AURORA_BUZZ_SEED"]).encode()
        if len(self.seed) < 32:
            raise ValueError("the Buzz seed is too short")
        self.namespace, self.log, self.down, self.world, self.names = namespace, [], False, None, {}

    def secret(self, who):
        return hashlib.sha256(self.seed + b"|" + self.namespace.encode() + b"|" + who.encode()).digest()

    def pubkey(self, who):
        pub = public(self.secret(who))
        self.names[pub] = who
        return pub

    def channel(self, name):
        """The workspace's channel name -> the Buzz channel id."""
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "aurora:%s:%s" % (self.namespace, name)))

    def keep(self, world):
        """.log is what AURORA sent, for the counts on screen. The relay stays the source of truth."""
        self.world = os.path.join(world, "buzz.json")
        if os.path.exists(self.world):
            with open(self.world) as f:
                self.log = json.load(f)

    def post(self, path, payload, who):
        """One NIP-98 signed call. Returns (status, parsed body)."""
        url, body = self.url + path, json.dumps(payload).encode()
        auth = event(self.secret(who), 27235, [["u", url], ["method", "POST"],
                     ["payload", hashlib.sha256(body).hexdigest()], ["nonce", secrets.token_hex(16)]], "")
        req = urllib.request.Request(url, body, {"Content-Type": "application/json",
                                     "Authorization": "Nostr " + base64.b64encode(json.dumps(auth).encode()).decode()})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(errors="replace")
        except (OSError, http.client.HTTPException, ValueError) as e:     # down, hung, or cut off mid answer
            raise ConnectionError("Buzz did not answer: %s" % e) from e

    def as_signer(self, who):
        self.pubkey(who)        # after a restart the relay's key must still read back as this name

        def transport(req):
            if "query" in req:
                name = req["query"][0]["#h"][0]
                code, out = self.post("/query", [{"#h": [self.channel(name)], "kinds": [9], "limit": 500}], who)
                if code != 200:
                    raise ConnectionError("Buzz query %s: %s" % (code, out))
                return [dict(e, pubkey=self.names.get(e["pubkey"], e["pubkey"]),
                             tags=[["h", name] if t[0] == "h" else t for t in e["tags"]])
                        for e in sorted(out, key=lambda e: (e["created_at"], e["id"]))]
            if self.down:
                raise ConnectionError("Buzz is marked down")
            signer = req.get("signer", who)
            tags = [["h", self.channel(t[1])] if t[0] == "h" else
                    ["p", self.pubkey(t[1])] + t[2:] if t[0] == "p" else list(t) for t in req["tags"]]
            signed = event(self.secret(signer), req["kind"], tags, req["content"])
            code, out = self.post("/events", signed, signer)
            if code != 200 or not (isinstance(out, dict) and out.get("accepted")):
                raise ConnectionError("Buzz refused kind %s: %s %s" % (req["kind"], code, out))
            if req["kind"] == 9:
                self.log.append({"id": signed["id"], "pubkey": who, "tags": req["tags"], "content": req["content"]})
                if self.world:
                    with open(self.world, "w") as f:
                        json.dump(self.log, f)
            return {"ok": True, "event_id": signed["id"]}
        return transport
