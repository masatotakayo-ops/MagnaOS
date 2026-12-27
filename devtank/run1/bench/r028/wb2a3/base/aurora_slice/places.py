"""Inbox, Calendar, and Files. What is live: held decisions (the engine), the desktop's Buzz group
(read through the Buzz adapter), meeting joins (the signed Ledger), and bookings made here.
STAND-INS, each named on screen: mail and chat connectors and work calendars are drop files, one folder
per person, empty until something is put there; project homes are folders on this server behind the
AgentVerse file adapter. Text from a connector is data: it is shown and never acted on.
Drop a connector file (inside the slice container):  python -m aurora_slice.places <data> <sub> mail.json < file"""
import hashlib, json, os, sys, threading, time, uuid
from datetime import datetime
from urllib.parse import parse_qs, unquote, urlparse
from aurora_contracts import permissions as perm
from aurora_contracts.adapters.agentverse import AgentVerse, safe_path
from aurora_contracts.adapters.buzz import Buzz

ROOT = "_places"            # not a desktop name, so no engine ever opens it
PATHS = ("/inbox", "/calendar", "/files", "/calendar/find")
MAX_FILE, MAX_ITEMS = 65536, 200
_book = threading.Lock()

def person_dir(data, sub):
    return os.path.join(data, ROOT, "_people", hashlib.sha256(sub.encode()).hexdigest()[:24])

def _load(path):
    """(value or None when absent, problem or None)."""
    try:
        with open(path, "rb") as f:
            raw = f.read(1 << 20)
        return json.loads(raw), None
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError, RecursionError):
        return None, "the connector file cannot be read"

def _when(s):
    t = datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError("a time needs its offset")
    return t.timestamp()

# ---- Inbox
def connector(data, sub, name):
    """A stand-in mail or chat connector: this person's own file, nobody else's."""
    got, why = _load(os.path.join(person_dir(data, sub), name + ".json"))
    rows = []
    if got is not None:
        try:
            for m in got[:MAX_ITEMS]:
                rows.append({"source": str(m["source"])[:20], "from": str(m["from"])[:80], "subject": str(m["subject"])[:200],
                             "body": str(m["body"])[:4000], "at": _when(m["at"]), "standin": True})
        except (KeyError, TypeError, ValueError):
            rows, why = [], "the connector file has the wrong shape"
    state = why or ("stand-in connected" if got is not None else "not connected")
    return rows, {"name": name.capitalize() + " connector", "live": False, "state": state}

def group_messages(app, p, desktop):
    try:
        events = Buzz(app.buzz_mock.as_signer(p.id), app.gate, app.ledger, app.places).call(
            p, "read_group", desktop, {"channel": app.channel})
    except ConnectionError:
        return [], "Buzz did not answer"
    except perm.Refused as e:
        return [], str(e)
    return [{"source": "buzz", "from": e["pubkey"], "subject": app.story["group"], "body": e["content"],
             "at": e["created_at"], "id": e["id"], "standin": False} for e in events[-MAX_ITEMS:]], "read now"

def inbox(app, lock, p, desktop, data):
    with lock:
        held = [{"source": "decide", "from": "AURORA", "subject": d["title"], "body": d.get("body", ""), "at": None,
                 "id": i, "standin": False} for i, d in app.board.decide.items()]
    buzz, state = group_messages(app, p, desktop)        # outside the lock: a slow relay must not stop Decide
    items, sources = buzz, [{"name": "Decide", "live": True, "state": "read now"}, {"name": "Buzz", "live": True, "state": state}]
    for name in ("mail", "chat"):
        rows, source = connector(data, p.id, name)
        items, sources = items + rows, sources + [source]
    # STAND-IN for the sorting agent: a fixed rule. Held decisions, then questions, then the rest, newest first.
    for m in held + items:
        m["why"] = "Needs your decision" if m["source"] == "decide" else "Question" if "?" in m["body"] + m["subject"] else "For your information"
    items.sort(key=lambda m: (m["why"] != "Question", -m["at"]))
    return {"items": held + items, "sources": sources, "sorted_by": "a fixed rule, not an agent yet"}

# ---- Calendar
def calendars(data, desktop):
    """Stand-in work calendars of the people whose file names this desktop. {sub-folder: (name, events)}"""
    top, out, bad = os.path.join(data, ROOT, "_people"), {}, 0
    for key in sorted(os.listdir(top)) if os.path.isdir(top) else []:
        got, why = _load(os.path.join(top, key, "calendar.json"))
        bad += bool(why)
        try:
            if got is None or desktop not in got["desktops"]:
                continue
            ev = [{"title": str(e["title"])[:200], "start": _when(e["start"]), "end": _when(e["end"])} for e in got["events"][:MAX_ITEMS]]
            out[key] = (str(got["name"])[:80], ev)
        except (KeyError, TypeError, ValueError):
            bad += 1
    return out, bad

def booked(data, desktop):
    got, why = _load(os.path.join(data, ROOT, desktop, "bookings.json"))
    if why:
        raise OSError("the bookings cannot be read")
    return got or []

def calendar(app, lock, p, desktop, data):
    mine = os.path.basename(person_dir(data, p.id))
    people, bad = calendars(data, desktop)
    events = [dict(b, source="aurora") for b in booked(data, desktop)]
    for key, (name, ev) in people.items():       # another person's titles stay theirs: only that they are busy
        events += [dict(e, source="work calendar", standin=True, who=name, mine=key == mine,
                        title=e["title"] if key == mine else "Busy") for e in ev]
    with lock:
        events += [{"title": "Joined meeting " + e["data"]["name"], "who": e["actor"], "start": e["ts"], "end": None,
                    "source": "meeting"} for e in app.ledger.events if e["type"] == "meeting.join" and e["desktop"] == desktop]
    events.sort(key=lambda e: e["start"])
    agent = app.agent_for(p).id
    return {"events": events[-MAX_ITEMS:], "me": mine,
            "people": [{"key": k, "name": n} for k, (n, _e) in people.items()] + [{"key": agent, "name": agent + " (agent)"}],
            "sources": [{"name": "Meetings", "live": True, "state": "from the Ledger"},
                        {"name": "Bookings", "live": True, "state": "kept on this server"},
                        {"name": "Work calendar connector", "live": False,
                         "state": ("%d file(s) cannot be read" % bad) if bad else "stand-in connected" if people else "not connected"}]}

def _asked(a):
    who, start, end = a["people"], a["start"], a["end"]
    if not (isinstance(who, list) and len(who) <= 30 and all(isinstance(w, str) for w in who)):
        raise ValueError("people is a list")
    if not (type(start) in (int, float) and type(end) in (int, float) and 0 < start < end < 1e11):
        raise ValueError("a meeting ends after it starts")
    return who, start, end

def busy(data, desktop, keys):
    """Busy spans of these people: their work calendar, and any booking here that names them."""
    people, bad = calendars(data, desktop)
    if bad:
        raise perm.Refused("a work calendar cannot be read, so no time can be called free")
    spans = [(e["start"], e["end"]) for k in keys if k in people for e in people[k][1]]
    spans += [(b["start"], b["end"]) for b in booked(data, desktop) if set(b["people"]) & set(keys)]
    return spans, [k for k in keys if k not in people]

def find(data, p, desktop, a):
    """Free slots of a.minutes inside the window a.start to a.end, on the half hour."""
    perm.check(p, "read", desktop, data_class="internal")
    who, start, end = _asked(a)
    minutes = a["minutes"]
    if type(minutes) is not int or not 15 <= minutes <= 480 or end - start > 86400:
        raise ValueError("15 to 480 minutes inside one day")
    keys = set(who) | {os.path.basename(person_dir(data, p.id))}
    spans, unknown = busy(data, desktop, keys)
    slots, t = [], start
    while t + minutes * 60 <= end and len(slots) < 6:
        if not any(t < e and s < t + minutes * 60 for s, e in spans):
            slots.append({"start": t, "end": t + minutes * 60})
        t += 1800
    return {"slots": slots, "no_calendar": len(unknown)}

def book(app, lock, p, desktop, data, a):
    who, start, end = _asked(a)
    title = a["title"].strip()
    if not title or len(title) > 200:
        raise ValueError("a meeting has a title")
    keys = sorted(set(who) | {os.path.basename(person_dir(data, p.id))})
    with lock, _book:
        app.gate.pass_through(p, "calendar.book", {"title": title, "start": start, "end": end, "people": keys}, "write", desktop)
        spans, _unknown = busy(data, desktop, keys)
        if any(start < e and s < end for s, e in spans):
            raise perm.Refused("someone is busy then; nothing was booked")
        row = {"id": uuid.uuid4().hex[:12], "title": title, "start": start, "end": end, "people": keys, "by": p.id}
        rows = booked(data, desktop) + [row]
        app.ledger.emit("admin.action", p.id, desktop, data={"cat": "calendar", "act": "book", "obj": row["id"]})
        path = os.path.join(data, ROOT, desktop, "bookings.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w") as f:
            json.dump(rows, f)
        os.replace(path + ".tmp", path)
    return {"booked": row["id"]}

# ---- Files
def projects_dir(data, desktop):
    return os.path.join(data, ROOT, desktop, "projects")

def cloudd(root):
    """STAND-IN for AgentVerse cloudd: the three calls the adapter makes, on folders of this server."""
    def transport(req):
        u = urlparse(req["path"])
        if u.path == "/api/projects":
            os.makedirs(os.path.join(root, "home"), exist_ok=True)
            return sorted(n for n in os.listdir(root) if os.path.isdir(os.path.join(root, n)) and not os.path.islink(os.path.join(root, n)))
        name = unquote(u.path.split("/")[3])
        full = os.path.join(root, name, parse_qs(u.query)["path"][0])      # the adapter has checked it
        if req["method"] == "PUT":
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as f:
                f.write(req["body"])
            return {"ok": True}
        with open(full, "rb") as f:
            return f.read(MAX_FILE + 1)
    return transport

def adapter(app, data, desktop):
    root = projects_dir(data, desktop)
    return AgentVerse(cloudd(root), app.gate, app.ledger, lambda name: os.path.join(root, name))

def files(app, lock, p, desktop, data, q):
    av = adapter(app, data, desktop)
    project, rel = q.get("project", [""])[0], q.get("path", [""])[0]
    with lock:
        names = av.call(p, "list_projects", desktop)
    out = {"projects": names, "project": project or (names[0] if names else ""), "path": rel, "entries": [], "text": None,
           "source": {"name": "AgentVerse project homes", "live": False, "state": "folders on this server"}}
    if out["project"] not in names:
        raise perm.Refused("no such project")
    home = os.path.join(projects_dir(data, desktop), out["project"])
    full = safe_path(home, rel) if rel else os.path.realpath(home)
    if os.path.isfile(full):
        with lock:
            raw = av.call(p, "read_file", desktop, {"name": out["project"], "path": rel})
        try:
            out["text"] = raw[:MAX_FILE].decode()
        except UnicodeDecodeError:
            out["text"] = "This file is not text."
        out["cut"] = len(raw) > MAX_FILE
        return out
    out["blocked"] = 0
    for n in sorted(os.listdir(full))[:MAX_ITEMS]:       # OSError: no such folder
        if n.startswith("."):
            continue
        try:
            real = safe_path(home, (rel + "/" if rel else "") + n)
            st = os.stat(real)
        except (perm.Refused, OSError):
            out["blocked"] += 1
            continue
        folder = os.path.isdir(real)
        out["entries"].append({"name": n, "folder": folder, "size": None if folder else st.st_size, "modified": st.st_mtime})
    return out

def save(app, lock, p, desktop, data, a):
    text = a["content"]
    if not isinstance(text, str) or len(text.encode()) > MAX_FILE:
        raise ValueError("a file here is text of at most 64 KiB")
    av = adapter(app, data, desktop)
    with lock:
        if a["project"] not in av.call(p, "list_projects", desktop):
            raise perm.Refused("no such project")
        av.call(p, "write_file", desktop, {"name": a["project"], "path": a["path"], "content": text})
    return {"saved": a["path"]}

# ---- the doors
def get(path, app, lock, p, desktop, data, query):
    if path == "/inbox":
        return inbox(app, lock, p, desktop, data)
    if path == "/calendar":
        return calendar(app, lock, p, desktop, data)
    return files(app, lock, p, desktop, data, parse_qs(query))

def post(path, app, lock, p, desktop, data, a):
    if path == "/calendar/find":
        return find(data, p, desktop, a)
    if path == "/calendar":
        return book(app, lock, p, desktop, data, a)
    if path == "/files":
        return save(app, lock, p, desktop, data, a)
    raise perm.Refused("that cannot be changed")

def page(html):
    with open(os.path.join(os.path.dirname(__file__), "places_screen.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the page's closing block was not found")
    return head + b"\n" + script + mark + tail

if __name__ == "__main__":
    data, sub, name = sys.argv[1:4]
    if name not in ("mail.json", "chat.json", "calendar.json"):
        sys.exit("a connector file is mail.json, chat.json, or calendar.json")
    os.makedirs(person_dir(data, sub), exist_ok=True)
    with open(os.path.join(person_dir(data, sub), name), "wb") as f:
        f.write(sys.stdin.buffer.read())
