"""Offline: the signer against BIP-340 test vector 0, and what the transport changes before it sends.
The live relay checks are deploy/staging/buzz_check.py."""
import hashlib, json
from aurora_slice import buzz_relay as br

def test_bip340_vector_0():
    assert br.public_key(3).upper() == "F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9"
    assert br.sign(3, bytes(32), bytes(32)).hex().upper() == (
        "E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA8215"
        "25F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0")

def test_names_become_what_the_relay_takes():
    relay, sent = br.RelayBuzz("http://relay:3000", "s" * 32), []
    relay.publish = lambda who, e: sent.append((who, e)) or {"accepted": True, "event_id": e["id"]}
    relay.as_signer("lena")({"kind": 9000, "content": "", "tags": [["h", "plant-leads"], ["p", "aurora-service"], ["role", "admin"]]})
    relay.as_signer("yield-analyst")({"kind": 9000, "content": "", "signer": "aurora-service", "tags": [["h", "plant-leads"]]})
    (who, e), (who2, e2) = sent
    assert e["tags"][0] == ["h", br.channel_uuid("plant-leads")] and len(e["tags"][0][1]) == 36
    assert e["tags"][1] == ["p", relay.pubkey("aurora-service")]
    assert who == "lena" and who2 == "aurora-service" and e2["pubkey"] == relay.pubkey("aurora-service")
    raw = json.dumps([0, e["pubkey"], e["created_at"], e["kind"], e["tags"], e["content"]], separators=(",", ":"))
    assert e["id"] == hashlib.sha256(raw.encode()).hexdigest()
