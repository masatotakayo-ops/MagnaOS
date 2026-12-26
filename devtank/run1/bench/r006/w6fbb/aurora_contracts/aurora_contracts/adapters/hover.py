"""Hover (safety check). A screener, not an actor: its answer can only make the gate stricter.
Its keyword rules miss most effects, so 'allow' from Hover never lifts a hold."""
from .base import BaseAdapter, read

G = "src-rust/src/guard.rs"
VERDICTS = {"allow": "allow", "ask": "hold", "confirm": "hold", "block": "block", "refuse": "block"}

def hint(raw):
    return VERDICTS.get(str(raw).lower(), "hold")

class Adapter(BaseAdapter):
    name, version = "hover", "de6046f"
    OPS = {"judge": read("judge", (G, "pub fn judge("))}
