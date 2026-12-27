"""The one door for Settings. A row is offered for change only when code reads it where it acts (LIVE),
and every reader asks the one holder at the moment of use, so a change needs no restart. Every other
setting is counted as not connected and is refused here: a saved value nothing reads is a false switch."""
import json, os
from aurora_contracts import permissions as perm, settings
from . import egress

AIR, MODEL, WORKER, WARN = "sys.airgap", "sys.model", "aur.worker_answer", "aur.warn"
# key -> (label on screen, where it is read)
LIVE = {AIR: ("Air-gapped mode", "core.Slice.airgapped"),
        MODEL: ("Model", "model.Model, through model.chosen"),
        WORKER: ("Answering a worker's own request", "core.Slice.answer_mode"),
        WARN: ("My budget warning, percent", "core.Slice.ask")}

def stored(holder, key):
    """What the holder has for a workspace setting now. No caller keeps a copy."""
    lock = holder.locks.get(key)
    return lock["value"] if lock else holder.values.get((key, "workspace"), settings.CATALOG[key]["default"])

def models():
    """The names the model service offers now."""
    url = os.environ.get("AURORA_MODEL_URL", "").rstrip("/")
    if not url:
        raise OSError("no model address is set")
    with egress.urlopen(url + "/api/tags", timeout=20) as r:
        return [m["name"] for m in json.load(r)["models"]]

def view(holder, p, offered=models):
    try:
        names, reachable = offered(), True
    except (OSError, perm.Refused):
        names, reachable = [], False
    rows = []
    for key, (label, _reader) in LIVE.items():
        s = settings.CATALOG[key]
        value = holder.get(key, p)
        may = p.kind == "person" and (s["scope"] in settings.PERSONAL or p.role in settings.BOSSES)
        row = {"key": key, "label": label, "type": s["type"], "value": value, "scope": s["scope"],
               "may_change": may and key not in holder.locks}
        if key == MODEL:
            row["options"] = [""] + sorted(set(names) | ({value} - {""}))
            row["default_name"] = os.environ.get("AURORA_MODEL") or "stand-in"
            row["reachable"] = reachable
        elif "options" in s:
            row["options"] = s["options"]
        if "min" in s:
            row["min"], row["max"] = s["min"], s["max"]
        rows.append(row)
    return {"rows": rows, "not_connected": len(settings.CATALOG) - len(LIVE)}

def change(holder, p, key, value, offered=models):
    """One change, one setting.changed entry. Asking for the value already in force writes nothing."""
    if key not in LIVE:
        raise perm.Refused("that setting is not connected yet")
    with holder.ledger.lock:          # compare and write as one step
        holder.admit(key, p, value)
        if key == MODEL and value and value not in offered():
            raise perm.Refused("the model service does not offer that model")
        if holder.get(key, p) == value:
            return {"changed": False, "value": value}
        holder.set(key, p, value)
    return {"changed": True, "value": value}

def page(html):
    """The served page with the Settings window fed by this API instead of the mockup's sample rows."""
    with open(os.path.join(os.path.dirname(__file__), "settings_screen.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the page's closing block was not found")
    return head + b"\n" + script + mark + tail
