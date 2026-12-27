"""Inbox, Calendar, and Files: each screen is one read, derived when asked and stored nowhere.

The law (tests/test_screens.py):
1. Every row names one declared source. A source that is "off" says why and has no row.
2. A read keeps no copy: a hold shown in Inbox is the hold in Decide, and leaves both together.
3. A read writes nothing: no Ledger entry, no file.
The caller holds the engine's lock and has already signed in the person for this desktop."""
import os
from urllib.parse import parse_qs

from aurora_contracts import permissions as perm
from aurora_contracts.adapters.agentverse import safe_path

LIMIT = 200

def _src(name, label, state, why=""):
    return {"name": name, "label": label, "state": state, "why": why}

def _off(name, label, kind):
    return _src(name, label, "off", "No %s connector is built." % kind)

def inbox(app, path):
    sources = [_src("decide", "Waiting on you", "live"),
               _src("ask", "Answers", "live"),
               _src("buzz", "Buzz", "partial", "Shows what AURORA sent. Messages written by others are not read."),
               _off("outlook", "Outlook", "mail"), _off("gmail", "Gmail", "mail"), _off("teams", "Teams", "chat"),
               _off("zoom", "Zoom", "chat"), _off("webex", "Webex", "chat")]
    rows = [{"id": i, "source": "decide", "section": "need", "title": d["title"], "text": d["body"]}
            for i, d in app.board.decide.items()]
    for j, p in reversed(list(app.plan.items())):
        if p.get("kind") == "answer" and j in app.jobs:
            job = app.jobs[j]
            rows.append({"id": j, "source": "ask", "section": "done" if job.state == "done" else "open",
                         "title": p["text"], "text": job.result if job.state == "done" else job.state})
    rows += [{"id": str(e["id"]), "source": "buzz", "section": "done", "title": "Sent by " + str(e["pubkey"]),
              "text": e["content"]} for e in reversed(app.buzz_mock.log[-LIMIT:]) if e.get("content")]
    return sources, rows, {"sorting": "Sorted by a fixed rule. No sorting agent is built."}

def calendar(app, path):
    sources = [_src("meetings", "Meetings joined", "partial",
                    "Shows joins the meeting server reported for agents. Nothing can be scheduled."),
               _off("outlook", "Outlook calendar", "calendar"), _off("google", "Google Calendar", "calendar"),
               _off("teams", "Teams calendar", "calendar")]
    rows = [{"id": str(e["seq"]), "source": "meetings", "title": e["data"]["name"], "text": e["actor"] + " joined",
             "at": e["ts"]} for e in reversed(app.ledger.events) if e["type"] == "meeting.join"][:LIMIT]
    return sources, rows, {"find_a_time": "Find a time is not built."}

def files(app, path):
    """Folders at the top are projects. STAND-IN: AgentVerse is not in the staging stack, so the
    folder is on the slice's own volume, one per desktop. The path rule is the real adapter's."""
    sources = [_src("folder", "Project files", "standin",
                    "AgentVerse is not running here. Files come from a folder on this server.")]
    root = os.path.join(app.folder, "files")
    here = safe_path(root, path) if path else os.path.realpath(root)
    rows = []
    for name in sorted(os.listdir(here)) if os.path.isdir(here) else []:
        rel = path + "/" + name if path else name
        try:
            full = safe_path(root, rel)          # a hidden name or a link that leaves is not listed
            st = os.stat(full)
        except (perm.Refused, OSError, ValueError):
            continue
        folder = os.path.isdir(full)
        rows.append({"id": rel, "source": "folder", "title": name, "folder": folder,
                     "size": None if folder else st.st_size, "at": st.st_mtime})
    return sources, rows[:LIMIT], {"path": path, "total": len(rows)}

SCREENS = {"inbox": inbox, "calendar": calendar, "files": files}

def read(name, app, desktop, query=""):
    """GET /screen/<name>. KeyError: no such screen. Refused: a path outside the desktop's folder."""
    path = parse_qs(query).get("path", [""])[0].strip("/") if query else ""
    sources, rows, extra = SCREENS[name](app, path)
    return dict(extra, screen=name, desktop=desktop, sources=sources, rows=rows)

def page(html):
    """The served page with these three windows fed by this read instead of the mockup's samples."""
    with open(os.path.join(os.path.dirname(__file__), "screens_ui.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the page's closing block was not found")
    return head + b"\n" + script + mark + tail
