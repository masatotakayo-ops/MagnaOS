"""The Settings screen's door: read and change workspace settings through the one shared holder.

Nothing is cached here or in the screen. Every desktop reads the same holder, the holder records each
change once in the workspace chain, and the workspace replays it at the next start."""
import json, os, urllib.request
from aurora_contracts import permissions as perm, settings

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "aur.answer_model"           # empty: the server's own AURORA_MODEL
READ_BY = {"sys.airgap": "Every desktop refuses its engine's outside calls.",
           "aur.worker_answer": "Every desktop, when a worker asks for a yes.",
           MODEL: "Ask the model, on every desktop.",
           "aur.gate": "Always on. Nothing turns it off."}

def server_model():
    return os.environ.get("AURORA_MODEL") or "stand-in"

def models():
    """The names the model service offers now. OSError when it cannot be asked."""
    with urllib.request.urlopen(os.environ.get("AURORA_MODEL_URL", "").rstrip("/") + "/api/tags", timeout=10) as r:
        return [m["name"] for m in json.load(r)["models"]]

def keys():
    return sorted((k for k, s in settings.CATALOG.items() if s["scope"] == "workspace" and s["owner"] == "AURORA"),
                  key=lambda k: (k not in READ_BY, k))

def view(top, p):
    try:
        names = models()
    except (OSError, ValueError, KeyError):
        names = None                     # said on the screen; the other settings still show
    out = []
    for k in keys():
        s = settings.CATALOG[k]
        value = top.settings.get(k, p)
        lock = top.settings.locks.get(k)
        row = {"key": k, "label": s["label"], "type": s["type"], "value": value, "read_by": READ_BY.get(k),
               "locked": bool(lock), "can_change": p.role in settings.BOSSES and k not in settings.FIXED}
        if "options" in s:
            row["options"] = s["options"]
        if k == MODEL:
            row.update(value=value or server_model(), options=names)
        out.append(row)
    return {"settings": out, "workspace_head": top.ledger.head()}

def change(top, p, key, value):
    """One change. The same value again is not a change and writes nothing."""
    if key not in keys():
        raise perm.Refused("not a workspace setting of this screen")
    top.settings.admit(key, p, value)          # who and what, before anything is asked or written
    if key == MODEL and value not in models():
        raise perm.Refused("the model service does not offer that model")
    with top.ledger.lock:                       # two equal posts at once record one change
        now = top.settings.get(key, p)
        if (now or (server_model() if key == MODEL else now)) == value:
            return {"changed": False, "value": value}
        top.settings.set(key, p, value)
    return {"changed": True, "value": value}

def add_screen(html):
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the mockup's closing block was not found")
    with open(os.path.join(HERE, "settings_screen.js"), "rb") as f:
        return head + b"\n" + f.read() + mark + tail
