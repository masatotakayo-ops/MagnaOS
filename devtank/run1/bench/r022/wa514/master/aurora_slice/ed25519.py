"""Ed25519 (RFC 8032), standard library only, so a verifier needs only the public key.
Not constant time: production signs with a vetted library or Buzz's own keys."""
import hashlib

p = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
d = -121665 * pow(121666, -1, p) % p
_I = pow(2, (p - 1) // 4, p)

def _add(P, Q):
    a = (P[1] - P[0]) * (Q[1] - Q[0]) % p
    b = (P[1] + P[0]) * (Q[1] + Q[0]) % p
    c = 2 * P[3] * Q[3] * d % p
    e = 2 * P[2] * Q[2] % p
    E, F, G, H = b - a, e - c, e + c, b + a
    return (E * F % p, G * H % p, F * G % p, E * H % p)

def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s:
        if s & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        s >>= 1
    return Q

def _x(y, sign):
    if y >= p:
        return None
    xx = (y * y - 1) * pow(d * y * y + 1, -1, p)
    x = pow(xx, (p + 3) // 8, p)
    if (x * x - xx) % p:
        x = x * _I % p
    if (x * x - xx) % p or (x == 0 and sign):
        return None
    return p - x if (x & 1) != sign else x

_gy = 4 * pow(5, -1, p) % p
_gx = _x(_gy, 0)
G = (_gx, _gy, 1, _gx * _gy % p)

def _enc(P):
    z = pow(P[2], -1, p)
    x, y = P[0] * z % p, P[1] * z % p
    return (y | ((x & 1) << 255)).to_bytes(32, "little")

def _dec(s):
    y = int.from_bytes(s, "little")
    sign, y = y >> 255, y & ((1 << 255) - 1)
    x = _x(y, sign)
    return None if x is None else (x, y, 1, x * y % p)

def _h(b):
    return int.from_bytes(hashlib.sha512(b).digest(), "little")

def _expand(secret):
    h = hashlib.sha512(secret).digest()
    a = int.from_bytes(h[:32], "little")
    return (a & ((1 << 254) - 8)) | (1 << 254), h[32:]

def public(secret):
    return _enc(_mul(_expand(secret)[0], G))

def sign(secret, msg, pub=None):
    a, prefix = _expand(secret)
    A = pub or _enc(_mul(a, G))
    r = _h(prefix + msg) % L
    R = _enc(_mul(r, G))
    s = (r + _h(R + A + msg) * a) % L
    return R + s.to_bytes(32, "little")

def verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    A, R = _dec(pub), _dec(sig[:32])
    s = int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= L:
        return False
    k = _h(sig[:32] + pub + msg) % L
    return _enc(_mul(s, G)) == _enc(_add(R, _mul(k, A)))
