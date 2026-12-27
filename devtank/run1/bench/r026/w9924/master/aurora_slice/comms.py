"""Inbox, Calendar, and Files: what the three screens read and change. One store per desktop.

Real: Buzz group messages (the Buzz adapter), holds and Decide (the engine), the signed Ledger.
STAND-INS, each behind an adapter and named on screen:
  mail and chat connector: keeps what is delivered to it; a reply leaves through the mail adapter after a yes.
  calendar connector: events kept on this server; no invitation is sent.
  file service: AgentVerse's file routes (cloudd api.rs:183-188) answered from a folder on this server.
Nothing here is seeded: a new desktop has no mail, no events, and no files."""
import base64, datetime, hashlib, json, os, re, shutil, sys, tempfile, time
from urllib.parse import parse_qs, unquote, urlparse
from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.agentverse import AgentVerse, safe_path
from aurora_contracts.adapters.base import Adapter, Op
from . import core, restore
from .ledger import encode

STANDIN_MAIL, STANDIN_CAL = "Stand-in mail and chat connector", "Stand-in calendar"
STANDIN_FILES = "Stand-in file service (AgentVerse is not running here)"
MAX_FILE = 49152

# ---- the stores ----
def _world(app, *part):
    path = os.path.join(app.folder, "world", *part)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

def _load(app, name):
    try:
        with open(_world(app, name)) as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def _save(app, name, rows):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(_world(app, name)))
    with os.fdopen(fd, "w") as f:
        json.dump(rows, f)
    os.replace(tmp, _world(app, name))

def _next(rows, prefix):
    return "%s%d" % (prefix, 1 + max([int(r["id"][len(prefix):]) for r in rows] or [0]))

def deliver(app, source, sender, address, subject, body):
    """The stand-in connector's own door: how a message arrives. No HTTP caller can reach it."""
    rows = _load(app, "inbox.json")
    rows.append({"id": _next(rows, "m"), "source": source, "from": sender, "address": address,
                 "subject": subject, "body": body, "at": int(time.time())})
    _save(app, "inbox.json", rows)
    return rows[-1]["id"]

# ---- calendar adapter and its stand-in ----
class Calendar(Adapter):
    component = "calendar"
    ops = (Op("list", "read", "calendar", "Show my calendar"),
           Op("add", "write", "calendar", "Put this on the calendar", ("title", "start", "end")),
           Op("remove", "delete", "calendar", "Remove this event", ("id",)))

    def validate(self, op, args):
        if op.name == "add":
            title = args["title"]
            if not isinstance(title, str) or not 0 < len(title.strip()) <= 120:
                raise perm.Refused("an event has a title of 1 to 120 characters")
            try:
                start, end = [datetime.datetime.strptime(args[k], "%Y-%m-%dT%H:%M") for k in ("start", "end")]
            except (ValueError, TypeError):
                raise perm.Refused("start and end are a date and a time")
            if end <= start:
                raise perm.Refused("an event ends after it starts")

    def build(self, op, args):
        return dict(args, do=op.name)

def _calendar_standin(app):
    def transport(req):
        rows = _load(app, "calendar.json")
        if req["do"] == "add":
            rows.append({"id": _next(rows, "e"), "title": req["title"].strip(), "start": req["start"], "end": req["end"]})
            _save(app, "calendar.json", rows)
        elif req["do"] == "remove":
            _save(app, "calendar.json", [r for r in rows if r["id"] != req["id"]])
        return sorted(rows, key=lambda r: (r["start"], r["id"]))
    return transport

def calendar(app):
    return Calendar(_calendar_standin(app), app.gate, app.ledger)

# ---- files: AgentVerse's own adapter, plus the list, folder, and delete routes cloudd has ----
class Files(AgentVerse):
    ops = AgentVerse.ops + (
        Op("list_dir", "read", "agentverse.fs_file", "Show the files", ("name",), ("path",)),
        Op("make_dir", "write", "agentverse.fs_file", "Make a folder", ("name", "path")),
        Op("remove_file", "delete", "agentverse.fs_file", "Delete this file", ("name", "path")))
    HTTP = dict(AgentVerse.HTTP, list_dir=("GET", "/api/projects/{name}/fs"),
                make_dir=("POST", "/api/projects/{name}/fs/mkdir"), remove_file=("DELETE", "/api/projects/{name}/fs"))

    def build(self, op, args):
        req = super().build(op, args)
        if op.name == "make_dir":
            req["path"] = req["path"].split("?")[0]
            req["body"] = {"path": args["path"]}
        return req

def project_of(desktop):
    return "d-" + hashlib.sha256(desktop.encode()).hexdigest()[:16]

def files_root(app):
    path = _world(app, "files", "x")[:-2]
    os.makedirs(path, exist_ok=True)
    return path

def _cloudd_standin(app):
    """Answers cloudd's file routes. It checks the path again itself: the folder is real."""
    def transport(req):
        u = urlparse(req["path"])
        rel = req["body"]["path"] if u.path.endswith("/mkdir") else parse_qs(u.query).get("path", [""])[0]
        root = files_root(app)
        full = safe_path(root, rel) if rel else os.path.realpath(root)
        try:
            if u.path.endswith("/fs/mkdir"):
                os.mkdir(full)
            elif u.path.endswith("/fs/file") and req["method"] == "PUT":
                with open(full, "wb") as f:
                    f.write(req["body"])
            elif u.path.endswith("/fs/file"):
                with open(full, "rb") as f:
                    return f.read(MAX_FILE + 1)
            elif req["method"] == "DELETE":
                if full == os.path.realpath(root):
                    raise perm.Refused("the top folder stays")
                os.rmdir(full) if os.path.isdir(full) else os.remove(full)
            else:
                out = []
                for e in os.scandir(full):
                    if e.name.startswith("."):
                        continue
                    link, st = e.is_symlink(), e.stat(follow_symlinks=False)
                    out.append({"name": e.name, "kind": "dir" if e.is_dir(follow_symlinks=False) else "file",
                                "link": link, "size": st.st_size, "mtime": int(st.st_mtime)})
                return {"entries": sorted(out, key=lambda r: (r["kind"] != "dir", r["name"].lower()))}
        except (FileNotFoundError, NotADirectoryError):
            raise perm.Refused("no such file or folder")
        except FileExistsError:
            raise perm.Refused("that name is taken")
        except IsADirectoryError:
            raise perm.Refused("that is a folder")
        except OSError as e:
            if e.errno == 39:
                raise perm.Refused("that folder is not empty")
            raise
        return {}
    return transport

def files(app):
    return Files(_cloudd_standin(app), app.gate, app.ledger, lambda name: files_root(app))

def _digest(path):
    if os.path.isdir(path):
        return "folder"
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

# ---- a hold: into Decide with what to do on a yes ----
def _hold(app, p, title, spec, call):
    spec = dict(spec, by=encode(p))
    for i, old in app.then.items():                  # asked twice is held once
        if old == spec and i in app.board.decide:
            return {"held": i}
    try:
        call()
    except gates.Held as h:
        app._show(h.item, None, title, "effect", spec, body=json.dumps(spec["args"], sort_keys=True))
        return {"held": h.item["id"]}
    raise perm.Refused("the gate did not hold it")

def release(app, x):
    """A person said yes. The engine calls this from _run; the yes is spent on exactly these bytes."""
    spec, desktop = x["spec"], x["desktop"]
    p, args = restore.who(spec["by"]), spec["args"]
    app._regrant(x)
    if spec["what"] == "reply":
        app.mail.call(p, "send", desktop, args, approval=x["token"])
        rows = _load(app, "sent.json")
        rows.append({"id": _next(rows, "s"), "to": args["to"], "body": args["body"], "re": spec["re"],
                     "by": p.id, "at": int(time.time())})
        _save(app, "sent.json", rows)
    elif spec["what"] == "event":
        calendar(app).call(p, "remove", desktop, args, approval=x["token"])
    else:
        full = safe_path(files_root(app), args["path"])
        if not os.path.exists(full) or _digest(full) != spec["was"]:
            app.gate._approved.pop(x["token"], None)
            app.ledger.emit("admin.action", "aurora", desktop,
                            data={"cat": "agentverse", "act": "not deleted, it changed", "obj": args["path"]})
            return
        files(app).call(p, "remove_file", desktop, args, approval=x["token"])

# ---- reads ----
def read(app, p, desktop, what, query):
    perm.check(p, "read", desktop, data_class="internal")
    with app.fenced():
        if what == "inbox":
            out = {"connector": STANDIN_MAIL, "mail": _load(app, "inbox.json"), "sent": _load(app, "sent.json"),
                   "chat": [], "chat_down": "", "group": app.story["group"],
                   "waiting": [{"id": i, "title": d["title"]} for i, d in app.board.decide.items()
                               if d["desktop"] == desktop]}
            agent = app.agent_for(p)
            try:
                got = app.buzz(agent).call(agent, "read_group", desktop, {"channel": app.channel})
                out["chat"] = [{"id": str(e["id"]), "from": e["pubkey"], "text": e["content"]} for e in got]
            except (OSError, perm.Refused) as e:
                out["chat_down"] = "The group chat cannot be read: %s" % e
            return out
        if what == "calendar":
            return {"connector": STANDIN_CAL, "events": calendar(app).call(p, "list", desktop)}
        path = query.get("path", [""])[0]
        args = dict({"name": project_of(desktop)}, **({"path": path} if path else {}))
        if what == "files":
            return dict(files(app).call(p, "list_dir", desktop, args), connector=STANDIN_FILES, path=path)
        if what == "file":
            data = files(app).call(p, "read_file", desktop, args)
            text = None if b"\0" in data else data[:MAX_FILE].decode("utf-8", "replace")
            return {"path": path, "text": text, "cut": len(data) > MAX_FILE}
    return None

# ---- changes ----
@core.operation
def change(app, p, desktop, what, a):
    perm.check(p, "write", desktop, data_class="internal")     # a Viewer changes nothing
    if what == "reply":
        mail = next((m for m in _load(app, "inbox.json") if m["id"] == a["id"]), None)
        text = a["text"].strip()
        if mail is None or not mail["address"]:
            raise perm.Refused("there is no message to reply to")
        if not 0 < len(text) <= 4000:
            raise perm.Refused("a reply has 1 to 4000 characters")
        args = {"to": mail["address"], "body": text}
        return _hold(app, p, "Send this reply to %s" % mail["address"],
                     {"do": "comms", "what": "reply", "args": args, "re": mail["id"]},
                     lambda: app.mail.call(p, "send", desktop, args))
    if what == "event":
        calendar(app).call(p, "add", desktop, {k: a[k] for k in ("title", "start", "end")})
        return {"done": True}
    if what == "event/remove":
        ev = next((e for e in _load(app, "calendar.json") if e["id"] == a["id"]), None)
        if ev is None:
            raise perm.Refused("no such event")
        args = {"id": ev["id"]}
        return _hold(app, p, "Remove the event: %s" % ev["title"], {"do": "comms", "what": "event", "args": args},
                     lambda: calendar(app).call(p, "remove", desktop, args))
    args = {"name": project_of(desktop), "path": a["path"]}
    if what == "write":
        data = base64.b64decode(a["data"], validate=True)
        if len(data) > MAX_FILE:
            raise perm.Refused("a file here is at most 48 KB")
        files(app).call(p, "write_file", desktop, dict(args, content=data))
        return {"done": True}
    if what == "mkdir":
        files(app).call(p, "make_dir", desktop, args)
        return {"done": True}
    if what == "remove":
        full = safe_path(files_root(app), a["path"])
        if not os.path.exists(full):
            raise perm.Refused("no such file or folder")
        return _hold(app, p, "Delete the file: %s" % a["path"],
                     {"do": "comms", "what": "file", "args": args, "was": _digest(full)},
                     lambda: files(app).call(p, "remove_file", desktop, args))
    raise perm.Refused("no such change")

def page(html):
    """The served page with the three windows drawn from /comms and nothing else."""
    with open(os.path.join(os.path.dirname(__file__), "comms_screen.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the page's closing block was not found")
    return head + b"\n" + script + mark + tail

if __name__ == "__main__":
    # python -m aurora_slice.comms <ledger folder> <source> <sender> <address> <subject> <body>
    class At:
        folder = sys.argv[1]
    print(deliver(At, *sys.argv[2:7]))
