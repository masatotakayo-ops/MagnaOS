#!/usr/bin/env python3
"""Crowd Reaction Swarm - state machine for a simulated population.

Pipeline:  init -> world -> cast -> castcheck -> [plan -> (dispatch) -> collect] x rounds
           -> report -> view      extras: inject, branch, ask, backtest, extend, status

All state lives in one run folder. Standard library only. No network.
"""
import argparse
import datetime
import html
import json
import math
import os
import random
import shutil
import statistics
import sys
from pathlib import Path

VENUES = ["square", "forum"]
DO = ["post", "reply", "share", "none"]

WORLD_TEMPLATE = {
    "question": "TODO: the question the simulation must answer",
    "stance_axis": "TODO: what +2 and -2 mean, e.g. '+2 = would buy at launch, -2 = would never buy'",
    "horizon": "TODO: the period the simulated rounds cover, e.g. 'the first four weeks after the announcement'",
    "outcomes": ["TODO: outcome A", "TODO: outcome B"],
    "entities": [{"id": "e1", "name": "TODO", "type": "org | group | product | policy | place | role", "summary": "TODO"}],
    "relations": [{"from": "e1", "to": "e2", "type": "TODO: regulates, competes with, supplies, ..."}],
    "facts": ["TODO: dated facts taken from the seed material, one per line"],
    "segments": [{"id": "s1", "name": "TODO", "share": 0.0, "description": "TODO: who they are and how they tend to react",
                  "source": "TODO: where the share comes from, or 'assumed'"}],
}


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def die(msg):
    print("ERROR: " + msg)
    sys.exit(1)


def write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_json(path, obj):
    write_text(path, json.dumps(obj, indent=1, ensure_ascii=False))


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        if default is not None:
            return default
        die("missing file: %s" % path)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die("bad JSON in %s: %s" % (path, exc))


def clamp(v, lo, hi, default):
    try:
        return max(lo, min(hi, type(default)(v)))
    except (TypeError, ValueError):
        return default


class Run:
    def __init__(self, root):
        self.root = Path(root)
        if not (self.root / "run.json").exists():
            die("%s is not a crowd run folder (no run.json). Use `init` first." % root)
        self.meta = read_json(self.root / "run.json")

    def save(self):
        write_json(self.root / "run.json", self.meta)

    def world(self):
        return read_json(self.root / "world.json")

    def personas(self):
        return [read_json(p) for p in sorted((self.root / "personas").glob("p*.json"))]

    def feed(self):
        return read_json(self.root / "feed.json", default=[])

    def rdir(self, rnd=None):
        return self.root / "rounds" / ("r%02d" % (rnd or self.meta["round"]))

    def need(self, *phases):
        if self.meta["phase"] not in phases:
            die("run is in phase '%s'. Run `status` to see the next action." % self.meta["phase"])

    def log(self, line):
        with open(self.root / "log.md", "a", encoding="utf-8") as fh:
            fh.write("- %s  %s\n" % (now(), line))


# --------------------------------------------------------------------------- init / world / cast


def cmd_init(a):
    root = Path(a.run)
    if (root / "run.json").exists():
        die("run already exists at %s" % root)
    if a.personas < 8:
        die("use at least 8 personas; fewer cannot show a population")
    meta = {"question": a.question, "created": now(), "seed": a.seed, "personas": a.personas, "rounds": a.rounds,
            "batch": a.batch, "round": 0, "phase": "world", "history": [], "events": {}, "next_msg": 1,
            "backtest": None, "parent": None, "see": 8}
    write_json(root / "run.json", meta)
    world = json.loads(json.dumps(WORLD_TEMPLATE))
    world["question"] = a.question
    write_json(root / "world.json", world)
    write_json(root / "feed.json", [])
    for d in ("seed", "personas", "memory", "rounds", "cast", "report", "interviews"):
        (root / d).mkdir(parents=True, exist_ok=True)
    write_text(root / "log.md", "# Run log\n\n- %s  run created: %d personas, %d rounds, seed %d\n" % (now(), a.personas, a.rounds, a.seed))
    print("Run created at %s" % root)
    print("NEXT: put the seed material in %s, fill %s from it (no TODO left), then run `world`." % (root / "seed", root / "world.json"))


def cmd_world(a):
    run = Run(a.run)
    run.need("world")
    w = run.world()
    if "TODO" in json.dumps(w):
        die("world.json still has TODO values. Fill it from the seed material.")
    for key in ("question", "stance_axis", "horizon"):
        if not str(w.get(key, "")).strip():
            die("world.json needs '%s'" % key)
    segs = w.get("segments") or []
    if len(segs) < 3:
        die("need at least 3 population segments; a crowd of one kind cannot disagree")
    ids = [s.get("id") for s in segs]
    if len(set(ids)) != len(ids) or not all(ids):
        die("every segment needs a unique id")
    total = sum(float(s.get("share", 0)) for s in segs)
    if abs(total - 1.0) > 0.02:
        die("segment shares must add up to 1.0 (they add up to %.2f)" % total)
    if len(w.get("facts") or []) < 5:
        die("need at least 5 facts from the seed material; personas reason from these")
    if len(w.get("entities") or []) < 3:
        die("need at least 3 entities")
    assumed = [s["name"] for s in segs if "assum" in str(s.get("source", "")).lower() or not s.get("source")]
    run.meta["phase"] = "cast"
    run.log("world accepted: %d segments, %d entities, %d facts" % (len(segs), len(w["entities"]), len(w["facts"])))
    run.save()
    print("World accepted: %d segments, %d entities, %d relations, %d facts." % (
        len(segs), len(w["entities"]), len(w.get("relations") or []), len(w["facts"])))
    if assumed:
        print("Note: segment shares are assumed, not sourced, for: %s. Say so in the report." % ", ".join(assumed))
    print("NEXT: `cast`")


def allocate(segs, n):
    raw = [(s["id"], float(s["share"]) * n) for s in segs]
    out = {sid: max(1, int(math.floor(x))) for sid, x in raw}
    rest = sorted(raw, key=lambda t: -(t[1] - math.floor(t[1])))
    i = 0
    while sum(out.values()) < n:
        out[rest[i % len(rest)][0]] += 1
        i += 1
    while sum(out.values()) > n:
        big = max(out, key=lambda k: out[k])
        out[big] -= 1
    return out


def world_brief(w):
    L = ["Question: %s" % w["question"], "Stance axis: %s" % w["stance_axis"], "Period simulated: %s" % w["horizon"], "", "Facts:"]
    L += ["- " + f for f in w["facts"]]
    L += ["", "Who and what is involved:"]
    L += ["- %s (%s): %s" % (e["name"], e.get("type", ""), e.get("summary", "")) for e in w["entities"]]
    names = {e["id"]: e["name"] for e in w["entities"]}
    rel = ["- %s %s %s" % (names.get(r["from"], r["from"]), r.get("type", "relates to"), names.get(r["to"], r["to"])) for r in w.get("relations") or []]
    if rel:
        L += ["", "Relations:"] + rel
    return "\n".join(L)


def cmd_cast(a):
    run = Run(a.run)
    run.need("cast")
    w = run.world()
    alloc = allocate(w["segments"], run.meta["personas"])
    pid, k, lines = 1, 0, []
    for s in w["segments"]:
        n = alloc[s["id"]]
        ids = ["p%03d" % (pid + i) for i in range(n)]
        pid += n
        for j in range(0, n, 6):
            k += 1
            chunk = ids[j:j + 6]
            out = "cast/out-%02d.json" % k
            shape = [{"id": chunk[0], "name": "an invented name", "segment": s["id"],
                      "profile": "2-3 sentences: age band, work, situation, what shapes their view",
                      "cares_about": ["..."], "information_diet": "where they get information and whom they trust",
                      "voice": "how they write: length, tone, vocabulary", "stance": 0, "conviction": 3,
                      "influence": 2, "activity": 0.6, "venue": "square"}]
            L = ["# Casting packet %d - segment %s" % (k, s["name"]), "",
                 "Run folder (paths are relative to it): %s" % run.root.resolve(), "",
                 "Write %d personas for a simulated population. They will react to events over several rounds, "
                 "so each must be a specific, believable individual, not a spokesperson for the segment." % len(chunk), "",
                 "## The world", "", world_brief(w), "",
                 "## This segment", "", "%s: %s  (about %.0f%% of the population)" % (s["name"], s["description"], 100 * float(s["share"])), "",
                 "## Rules", "",
                 "- Use exactly these ids, in order: %s" % ", ".join(chunk),
                 "- Every persona is an invented composite. Do not write a persona as a named real person. "
                 "Institutions may be mentioned as institutions.",
                 "- People in one segment still differ. Spread stance, conviction and temperament the way the "
                 "segment description implies; do not give everyone the same view.",
                 "- stance: integer -2..2 on the stance axis, before anything happens. conviction: 1 (easily moved) to 5.",
                 "- influence: 1 (few listen) to 5 (many listen). Most people are 1 or 2. activity: 0.2 (rarely speaks) to 1.0.",
                 "- venue: `square` for short public posts, `forum` for longer threaded discussion.",
                 "- Give each a reason for their stance that comes from their situation, not from the question's wording.", "",
                 "Write a JSON list of %d personas to `%s` in this shape:" % (len(chunk), out), "", "```json",
                 json.dumps(shape, indent=1), "```", "", "Do not edit any other file. Reply with one line."]
            write_text(run.root / "cast" / ("packet-%02d.md" % k), "\n".join(L) + "\n")
            lines.append("  %s  ->  %s" % (run.root / "cast" / ("packet-%02d.md" % k), run.root / out))
    run.meta["cast_packets"] = k
    run.meta["phase"] = "castcheck"
    run.log("cast planned: %s" % alloc)
    run.save()
    print("Casting planned: " + ", ".join("%s %d" % (sid, n) for sid, n in alloc.items()))
    print("DISPATCH one fresh subagent per casting packet, in parallel:")
    print("\n".join(lines))
    print("NEXT: when they have finished, run `castcheck`.")


def cmd_castcheck(a):
    run = Run(a.run)
    run.need("castcheck")
    w = run.world()
    seg_ids = {s["id"] for s in w["segments"]}
    got = {}
    for k in range(1, run.meta["cast_packets"] + 1):
        path = run.root / "cast" / ("out-%02d.json" % k)
        if not path.exists():
            die("casting output missing: %s. Dispatch that packet (again)." % path)
        data = read_json(path)
        if not isinstance(data, list):
            die("%s must be a JSON list of personas" % path)
        for p in data:
            if not isinstance(p, dict) or not p.get("id") or p.get("segment") not in seg_ids or not p.get("profile"):
                die("%s has a persona without id, a known segment, or a profile" % path)
            got[p["id"]] = {
                "id": p["id"], "name": str(p.get("name", p["id"]))[:60], "segment": p["segment"],
                "profile": str(p["profile"])[:600], "cares_about": [str(x)[:80] for x in (p.get("cares_about") or [])][:6],
                "information_diet": str(p.get("information_diet", ""))[:200], "voice": str(p.get("voice", ""))[:200],
                "stance": clamp(p.get("stance"), -2, 2, 0), "conviction": clamp(p.get("conviction"), 1, 5, 3),
                "influence": clamp(p.get("influence"), 1, 5, 2), "activity": clamp(p.get("activity"), 0.2, 1.0, 0.6),
                "venue": p.get("venue") if p.get("venue") in VENUES else "square", "stance0": clamp(p.get("stance"), -2, 2, 0)}
    if len(got) != run.meta["personas"]:
        die("expected %d personas, found %d. Check the casting outputs for missing or repeated ids." % (run.meta["personas"], len(got)))
    for seg in seg_ids:
        st = [p["stance"] for p in got.values() if p["segment"] == seg]
        if len(st) >= 4 and len(set(st)) == 1:
            print("Note: every persona in segment %s starts at the same stance (%d). Check that this is intended." % (seg, st[0]))
    for pid, p in got.items():
        write_json(run.root / "personas" / (pid + ".json"), p)
        write_json(run.root / "memory" / (pid + ".json"), [])
    run.meta["phase"] = "plan"
    stats = compute_stats(run, 0)
    run.meta["history"] = [stats]
    run.log("cast accepted: %d personas, starting stance %.2f" % (len(got), stats["overall"]))
    run.save()
    print("Cast accepted: %d personas. Starting weighted stance %.2f (scale -2..2)." % (len(got), stats["overall"]))
    print("NEXT: `plan` (round 1), or `inject` an event first.")


# --------------------------------------------------------------------------- stats


def weights(run, personas):
    w = run.world()
    share = {s["id"]: float(s["share"]) for s in w["segments"]}
    count = {}
    for p in personas:
        count[p["segment"]] = count.get(p["segment"], 0) + 1
    return {p["id"]: share[p["segment"]] / count[p["segment"]] for p in personas}


def compute_stats(run, rnd):
    personas = run.personas()
    w = run.world()
    wt = weights(run, personas)
    tot = sum(wt.values()) or 1.0
    overall = sum(wt[p["id"]] * p["stance"] for p in personas) / tot
    spread = math.sqrt(sum(wt[p["id"]] * (p["stance"] - overall) ** 2 for p in personas) / tot)
    seg = {}
    for s in w["segments"]:
        vals = [p["stance"] for p in personas if p["segment"] == s["id"]]
        seg[s["id"]] = round(statistics.mean(vals), 3) if vals else None
    band = {"for": 0.0, "neutral": 0.0, "against": 0.0}
    for p in personas:
        band["for" if p["stance"] > 0 else ("against" if p["stance"] < 0 else "neutral")] += wt[p["id"]] / tot
    feed = [m for m in run.feed() if m["round"] == rnd]
    return {"round": rnd, "overall": round(overall, 3), "spread": round(spread, 3), "segments": seg,
            "share": {k: round(v, 3) for k, v in band.items()}, "messages": len(feed),
            "moved": sum(1 for p in personas if p.get("last_move") == rnd)}


def engagement(m, feed_index):
    return m.get("likes", 0) + 2 * m.get("shares", 0) + 2 * feed_index.get(m["id"], 0)


# --------------------------------------------------------------------------- plan / collect


def cmd_inject(a):
    run = Run(a.run)
    rnd = a.round or run.meta["round"] + 1
    if rnd <= run.meta["round"]:
        die("round %d has already been planned; inject into round %d or later" % (rnd, run.meta["round"] + 1))
    run.meta["events"].setdefault(str(rnd), []).append(a.text)
    run.log("event injected for round %d: %s" % (rnd, a.text))
    run.save()
    print("Event set for round %d." % rnd)


def cmd_extend(a):
    run = Run(a.run)
    run.meta["rounds"] += a.rounds
    if run.meta["phase"] in ("report", "done"):
        run.meta["phase"] = "plan"
    run.save()
    print("Run extended to %d rounds. NEXT: `plan`" % run.meta["rounds"])


def cmd_plan(a):
    run = Run(a.run)
    run.need("plan")
    meta = run.meta
    if meta["round"] >= meta["rounds"]:
        die("all %d rounds are done. Run `report`, or `extend` the run." % meta["rounds"])
    meta["round"] += 1
    rnd = meta["round"]
    rng = random.Random(meta["seed"] * 1009 + rnd)
    w = run.world()
    personas = run.personas()
    feed = run.feed()
    replies = {}
    for m in feed:
        if m.get("parent"):
            replies[m["parent"]] = replies.get(m["parent"], 0) + 1
    by_id = {m["id"]: m for m in feed}
    pmap = {p["id"]: p for p in personas}
    active = [p for p in personas if rng.random() < p["activity"]]
    floor = max(4, int(math.ceil(0.4 * len(personas))))
    if len(active) < floor:
        rest = [p for p in personas if p not in active]
        rng.shuffle(rest)
        active += rest[:floor - len(active)]
    events = meta["events"].get(str(rnd), [])
    earlier = ["round %s: %s" % (k, e) for k in sorted(meta["events"], key=int) if int(k) < rnd for e in meta["events"][k]]
    brief = world_brief(w)
    if earlier:
        brief += "\n\nEvents in earlier rounds:\n" + "\n".join("- " + e for e in earlier)

    def seen_by(p):
        pool = [m for m in feed if m["persona"] != p["id"]]
        scored = []
        for m in pool:
            s = engagement(m, replies) * (0.6 ** (rnd - 1 - m["round"]))
            s += 2.0 * pmap[m["persona"]]["influence"] * (0.6 ** (rnd - 1 - m["round"]))
            s += 3.0 if m["segment"] == p["segment"] else 0.0
            s += 2.0 if m["venue"] == p["venue"] else 0.0
            s += 6.0 if m.get("parent") and by_id.get(m["parent"], {}).get("persona") == p["id"] else 0.0
            scored.append((s + rng.random(), m))
        scored.sort(key=lambda t: -t[0])
        top = [m for _, m in scored[:meta["see"] - 2]]
        tail = [m for _, m in scored[meta["see"] - 2:]]
        rng.shuffle(tail)
        return top + tail[:2]

    order = sorted(active, key=lambda p: (rng.random()))
    order.sort(key=lambda p: p["segment"])
    # deal round-robin so that one packet mixes segments
    k = max(1, math.ceil(len(order) / meta["batch"]))
    groups = [order[i::k] for i in range(k)]
    rdir = run.rdir()
    lines = []
    for gi, group in enumerate([g for g in groups if g], 1):
        out = "rounds/r%02d/out/k%02d.json" % (rnd, gi)
        L = ["# Simulation packet %d - round %d of %d" % (gi, rnd, meta["rounds"]), "",
             "Run folder (paths are relative to it): %s" % run.root.resolve(), "",
             "You will act for %d simulated people, one at a time. For each, use only that person's card, memory "
             "and what they see. They do not know each other's cards. Do not make them agree with each other or "
             "with you. People are inconsistent, busy and partial; let them be." % len(group), "",
             "## The world", "", brief, ""]
        if events:
            L += ["## What happened this round", ""] + ["- " + e for e in events] + [""]
        elif rnd == 1:
            L += ["## What happened this round", "", "- The situation in the question has just become known.", ""]
        for p in group:
            mem = read_json(run.root / "memory" / (p["id"] + ".json"), default=[])
            L += ["## %s - %s" % (p["id"], p["name"]), "",
                  "Profile: %s" % p["profile"],
                  "Cares about: %s" % ", ".join(p["cares_about"]),
                  "Gets information from: %s" % p["information_diet"],
                  "Writes like: %s" % p["voice"],
                  "Stance now: %d (conviction %d of 5). Usual venue: %s." % (p["stance"], p["conviction"], p["venue"]), "",
                  "Memory:"]
            L += ["- " + x for x in mem] or ["- (nothing yet)"]
            L += ["", "Sees:"]
            seen = seen_by(p)
            for m in seen:
                tag = "reply to %s" % m["parent"] if m.get("parent") else m["kind"]
                L += ["- %s [%s, %s, %s] %s: %s" % (m["id"], m["venue"], tag, "%d likes" % m.get("likes", 0),
                                                    pmap[m["persona"]]["name"], m["text"])]
            if not seen:
                L += ["- (nothing posted yet)"]
            L += [""]
        shape = {"round": rnd, "actions": [{"persona": group[0]["id"], "do": "post | reply | share | none", "venue": "square | forum",
                                            "target": "message id for reply or share, else null",
                                            "text": "what they write, in their own voice (empty for none)",
                                            "likes": ["ids of up to 3 seen messages they would like"],
                                            "stance": 0, "memory": "one line: what they now think or remember"}]}
        L += ["## What to write", "",
              "One action per person, in the order above. Most people most of the time do little: `none` with a "
              "like or two is a normal action. A stance moves only for a reason that person would accept, and a "
              "conviction of 4 or 5 rarely moves at all. Square posts are short (under 280 characters); forum "
              "posts may run to a paragraph. No real named individuals are quoted or impersonated.", "",
              "Write JSON to `%s` in this shape:" % out, "", "```json", json.dumps(shape, indent=1), "```", "",
              "Do not edit any other file. Reply with one line."]
        write_text(rdir / "packets" / ("k%02d.md" % gi), "\n".join(L) + "\n")
        lines.append("  %s  ->  %s" % (rdir / "packets" / ("k%02d.md" % gi), run.root / out))
    (rdir / "out").mkdir(parents=True, exist_ok=True)
    write_json(rdir / "plan.json", {"round": rnd, "active": [p["id"] for p in active],
                                    "packets": [[p["id"] for p in g] for g in groups if g], "events": events})
    meta["phase"] = "dispatch"
    run.log("round %d planned: %d of %d personas active, %d packets" % (rnd, len(active), len(personas), len(lines)))
    run.save()
    print("Round %d of %d planned: %d of %d personas active, in %d packets." % (rnd, meta["rounds"], len(active), len(personas), len(lines)))
    print("DISPATCH one fresh subagent per packet, in parallel:")
    print("\n".join(lines))
    print("NEXT: when they have finished, run `collect`.")


def cmd_collect(a):
    run = Run(a.run)
    run.need("dispatch")
    meta = run.meta
    rnd, rdir = meta["round"], run.rdir()
    plan = read_json(rdir / "plan.json")
    feed = run.feed()
    by_id = {m["id"]: m for m in feed}
    problems, acted = [], set()
    for gi, group in enumerate(plan["packets"], 1):
        path = rdir / "out" / ("k%02d.json" % gi)
        data = None
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append("packet %d output is not valid JSON (%s)" % (gi, exc))
        if not isinstance(data, dict) or not isinstance(data.get("actions"), list):
            problems.append("packet %d gave no actions; its %d personas stay silent this round" % (gi, len(group)))
            continue
        for act in data["actions"]:
            pid = act.get("persona") if isinstance(act, dict) else None
            if pid not in group or pid in acted:
                continue
            acted.add(pid)
            p = read_json(run.root / "personas" / (pid + ".json"))
            for mid in (act.get("likes") or [])[:3]:
                if mid in by_id and by_id[mid]["persona"] != pid:
                    by_id[mid]["likes"] = by_id[mid].get("likes", 0) + 1
            do = act.get("do") if act.get("do") in DO else "none"
            target = act.get("target") if act.get("target") in by_id else None
            text = str(act.get("text") or "").strip()
            if do in ("reply", "share") and not target:
                do = "post" if text else "none"
            if do == "share":
                by_id[target]["shares"] = by_id[target].get("shares", 0) + 1
            if do != "none" and (text or do == "share"):
                venue = act.get("venue") if act.get("venue") in VENUES else p["venue"]
                m = {"id": "m%04d" % meta["next_msg"], "round": rnd, "persona": pid, "segment": p["segment"], "venue": venue,
                     "kind": do, "parent": target if do in ("reply", "share") else None,
                     "text": text[:280 if venue == "square" else 900], "likes": 0, "shares": 0, "stance": p["stance"]}
                meta["next_msg"] += 1
                feed.append(m)
                by_id[m["id"]] = m
            new = clamp(act.get("stance"), -2, 2, p["stance"])
            if abs(new - p["stance"]) > 1:      # nobody jumps more than one step in a round
                new = p["stance"] + (1 if new > p["stance"] else -1)
            if new != p["stance"]:
                p["last_move"] = rnd
            p["stance"] = new
            write_json(run.root / "personas" / (pid + ".json"), p)
            note = str(act.get("memory") or "").strip()
            if note:
                mem = read_json(run.root / "memory" / (pid + ".json"), default=[])
                mem.append("r%d: %s" % (rnd, note[:240]))
                write_json(run.root / "memory" / (pid + ".json"), mem[-10:])
    write_json(run.root / "feed.json", feed)
    stats = compute_stats(run, rnd)
    write_json(rdir / "stats.json", stats)
    meta["history"].append(stats)
    prev = meta["history"][-2]
    done = rnd >= meta["rounds"]
    meta["phase"] = "report" if done else "plan"
    run.log("round %d collected: %d messages, stance %.2f (was %.2f)" % (rnd, stats["messages"], stats["overall"], prev["overall"]))
    run.save()
    print("Round %d: %d messages, %d personas changed stance." % (rnd, stats["messages"], stats["moved"]))
    print("Weighted stance %.2f (was %.2f). For %.0f%%, neutral %.0f%%, against %.0f%%. Spread %.2f." % (
        stats["overall"], prev["overall"], 100 * stats["share"]["for"], 100 * stats["share"]["neutral"],
        100 * stats["share"]["against"], stats["spread"]))
    for p in problems:
        print("  note: " + p)
    print("NEXT: " + ("`report`" if done else "`plan` (round %d), or `inject` an event first" % (rnd + 1)))


# --------------------------------------------------------------------------- report / view / ask


def top_messages(run, n=20):
    feed = run.feed()
    replies = {}
    for m in feed:
        if m.get("parent"):
            replies[m["parent"]] = replies.get(m["parent"], 0) + 1
    return sorted(feed, key=lambda m: -engagement(m, replies))[:n], replies


def cmd_report(a):
    run = Run(a.run)
    run.need("report", "done")
    meta, w = run.meta, run.world()
    personas = {p["id"]: p for p in run.personas()}
    segs = w["segments"]
    hist = meta["history"]
    top, replies = top_messages(run)
    L = ["# Report packet", "", "Run folder (paths are relative to it): %s" % run.root.resolve(), "",
         "You are the report writer for a simulated-population run. Write the forecast from what the simulated "
         "people actually did, not from your own view of the question. You may read `feed.json`, `personas/`, "
         "`memory/` and `rounds/*/stats.json` to check anything.", "",
         "## The world", "", world_brief(w), "",
         "Outcomes to forecast: %s" % "; ".join(w.get("outcomes") or ["(none listed - state the likely outcomes yourself)"]), "",
         "## Segments", ""]
    L += ["- %s (%s): %.0f%% of the population, share source: %s" % (s["id"], s["name"], 100 * float(s["share"]), s.get("source", "not given")) for s in segs]
    L += ["", "## Stance by round (scale -2..2; round 0 is the starting point)", "",
          "| Round | Overall | Spread | For | Neutral | Against | " + " | ".join(s["id"] for s in segs) + " | Messages |",
          "|---|---|---|---|---|---|" + "---|" * len(segs) + "---|"]
    for h in hist:
        L += ["| %d | %.2f | %.2f | %.0f%% | %.0f%% | %.0f%% | %s | %d |" % (
            h["round"], h["overall"], h["spread"], 100 * h["share"]["for"], 100 * h["share"]["neutral"], 100 * h["share"]["against"],
            " | ".join("%.2f" % h["segments"][s["id"]] if h["segments"].get(s["id"]) is not None else "-" for s in segs), h["messages"])]
    ev = [(int(k), v) for k, v in meta["events"].items()]
    if ev:
        L += ["", "## Events injected", ""] + ["- round %d: %s" % (k, "; ".join(v)) for k, v in sorted(ev)]
    L += ["", "## Most amplified messages", ""]
    L += ["- %s r%d [%s, %s] %s (stance %d): %s  (%d likes, %d shares, %d replies)" % (
        m["id"], m["round"], m["segment"], m["venue"], personas[m["persona"]]["name"], m["stance"], m["text"],
        m.get("likes", 0), m.get("shares", 0), replies.get(m["id"], 0)) for m in top]
    bt = meta.get("backtest")
    L += ["", "## What to write", "",
          "Write the report to `report/report.md` with exactly these sections:", "",
          "1. **Forecast** - the answer to the question as a range or a probability for each outcome, in two or three sentences.",
          "2. **How the population moved** - by segment, from the table. Which segments moved, which held.",
          "3. **What drove it** - the arguments and messages that changed minds, with message ids. Which arguments failed.",
          "4. **Turning points** - the rounds or events where the direction changed.",
          "5. **What would change the forecast** - the two or three conditions most likely to flip it.",
          "6. **Limits** - state plainly: this is one simulated run of %d invented personas; %s; segment shares that were "
          "assumed; and anything in the run that looked artificial (everyone agreeing, nobody ignoring the topic)." % (
              len(personas), ("the method was backtested on a known case with result: %s (%s)" % (bt["result"], bt["note"])) if bt
              else "the method has NOT been backtested on a known case, so its accuracy is unknown"), "",
          "Quote messages by id. Do not present the forecast as a fact about real people. Reply with one line."]
    write_text(run.root / "report" / "packet.md", "\n".join(L) + "\n")
    meta["phase"] = "done"
    run.save()
    cmd_view(a, quiet=True)
    print("Report packet written. DISPATCH one fresh subagent:")
    print("  %s  ->  %s" % (run.root / "report" / "packet.md", run.root / "report" / "report.md"))
    print("The feed viewer is at %s" % (run.root / "feed.html"))
    print("NEXT: send the user report/report.md and feed.html. Use `ask` to interview a persona, `branch` for a what-if.")


def cmd_view(a, quiet=False):
    run = Run(a.run)
    meta, w = run.meta, run.world()
    personas = {p["id"]: p for p in run.personas()}
    feed, hist, segs = run.feed(), meta["history"], w["segments"]
    palette = ["#2f6fde", "#1f9d6b", "#d9483b", "#8a6d1f", "#4b5563", "#0e7490", "#9a3412", "#3f6212"]
    color = {s["id"]: palette[i % len(palette)] for i, s in enumerate(segs)}
    W, H, pad = 720, 240, 36
    n = max(1, len(hist) - 1)

    def xy(i, v):
        return pad + (W - 2 * pad) * i / n, H / 2 - (H / 2 - 24) * (v / 2.0)

    lines = []
    for s in segs:
        pts = [xy(i, h["segments"][s["id"]]) for i, h in enumerate(hist) if h["segments"].get(s["id"]) is not None]
        if pts:
            lines.append('<polyline fill="none" stroke="%s" stroke-width="1.5" opacity=".75" points="%s"/>' % (
                color[s["id"]], " ".join("%.1f,%.1f" % p for p in pts)))
    pts = [xy(i, h["overall"]) for i, h in enumerate(hist)]
    lines.append('<polyline fill="none" stroke="#111" stroke-width="2.5" points="%s"/>' % " ".join("%.1f,%.1f" % p for p in pts))
    grid = "".join('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#e5e7eb"/><text x="6" y="%.1f" class="ax">%+d</text>' % (
        pad, W - pad, xy(0, v)[1], xy(0, v)[1], xy(0, v)[1] + 4, v) for v in (-2, -1, 0, 1, 2))
    ticks = "".join('<text x="%.1f" y="%d" class="ax" text-anchor="middle">%d</text>' % (xy(i, 0)[0], H - 4, h["round"]) for i, h in enumerate(hist))
    legend = '<span class="lg"><i style="background:#111"></i>Overall</span>' + "".join(
        '<span class="lg"><i style="background:%s"></i>%s</span>' % (color[s["id"]], html.escape(s["name"])) for s in segs)
    children = {}
    for m in feed:
        if m.get("parent") and m["kind"] == "reply":
            children.setdefault(m["parent"], []).append(m)

    def card(m, depth=0):
        p = personas[m["persona"]]
        shared = ""
        if m["kind"] == "share" and m.get("parent"):
            src = next((x for x in feed if x["id"] == m["parent"]), None)
            if src:
                shared = '<div class="sh">shared %s: %s</div>' % (html.escape(personas[src["persona"]]["name"]), html.escape(src["text"]))
        out = ('<div class="m" data-seg="%s" data-venue="%s" style="margin-left:%dpx;border-left-color:%s">'
               '<div class="h"><b>%s</b><span class="chip" style="color:%s">%s</span><span class="mut">%s · stance %+d · %s</span></div>'
               '<div class="t">%s</div>%s<div class="mut">%d likes · %d shares</div></div>') % (
            m["segment"], m["venue"], depth * 22, color[m["segment"]], html.escape(p["name"]), color[m["segment"]],
            html.escape(next(s["name"] for s in segs if s["id"] == m["segment"])), m["venue"], m["stance"], m["id"],
            html.escape(m["text"]), shared, m.get("likes", 0), m.get("shares", 0))
        for c in children.get(m["id"], []):
            out += card(c, min(depth + 1, 3))
        return out

    body = ""
    for h in hist[1:]:
        r = h["round"]
        ev = meta["events"].get(str(r), [])
        body += '<h2>Round %d<span class="mut"> · stance %+.2f · %d messages</span></h2>' % (r, h["overall"], h["messages"])
        body += "".join('<div class="ev">Event: %s</div>' % html.escape(e) for e in ev)
        body += "".join(card(m) for m in feed if m["round"] == r and not (m.get("parent") and m["kind"] == "reply"))
    opts = "".join('<option value="%s">%s</option>' % (s["id"], html.escape(s["name"])) for s in segs)
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Crowd run - %s</title><style>
body{font:15px/1.5 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#111;background:#fafafa;margin:0}
main{max-width:780px;margin:0 auto;padding:28px 18px 80px}h1{font-size:21px;line-height:1.3;margin:0 0 6px}
h2{font-size:15px;margin:34px 0 10px;padding-top:14px;border-top:1px solid #e5e7eb}.mut{color:#6b7280;font-size:12.5px;font-weight:400}
.box{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:14px;margin:16px 0}svg{width:100%%;height:auto;display:block}
.ax{font-size:10px;fill:#6b7280}.lg{display:inline-flex;align-items:center;gap:6px;margin:6px 14px 0 0;font-size:12.5px}
.lg i{width:14px;height:3px;display:inline-block;border-radius:2px}
.m{background:#fff;border:1px solid #e5e7eb;border-left:3px solid #999;border-radius:8px;padding:10px 12px;margin:8px 0}
.h{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}.chip{font-size:12px;font-weight:600}.t{margin:4px 0;white-space:pre-wrap}
.sh{border-left:2px solid #e5e7eb;padding-left:8px;color:#4b5563;font-size:13.5px;margin:4px 0}
.ev{background:#fff7ed;border:1px solid #fed7aa;border-radius:8px;padding:8px 12px;margin:8px 0;font-size:14px}
select{font:inherit;padding:5px 8px;border:1px solid #d1d5db;border-radius:6px;background:#fff;margin-right:8px}
.warn{font-size:13px;color:#4b5563}</style></head><body><main>
<h1>%s</h1><div class="mut">%s · %d invented personas · %d rounds · stance axis: %s</div>
<div class="box"><svg viewBox="0 0 %d %d" role="img" aria-label="Stance by round">%s%s%s</svg><div>%s</div>
<div class="mut" style="margin-top:6px">Mean stance by round, -2 to +2. Round 0 is the starting point.</div></div>
<p class="warn">This is a simulation. Every person here is invented and every message was written by an AI model. It shows how a modelled population might react; it is not a record of what real people said or will do.</p>
<div><select id="fs"><option value="">All segments</option>%s</select><select id="fv"><option value="">Both venues</option><option value="square">Square</option><option value="forum">Forum</option></select></div>
%s</main><script>
const fs=document.getElementById('fs'),fv=document.getElementById('fv');
function f(){document.querySelectorAll('.m').forEach(e=>{e.style.display=((!fs.value||e.dataset.seg===fs.value)&&(!fv.value||e.dataset.venue===fv.value))?'':'none'})}
fs.onchange=f;fv.onchange=f;</script></body></html>""" % (
        html.escape(w["question"][:80]), html.escape(w["question"]), html.escape(w["horizon"]), len(personas), len(hist) - 1,
        html.escape(w["stance_axis"]), W, H, grid, "".join(lines), ticks, legend, opts, body)
    write_text(run.root / "feed.html", page)
    if not quiet:
        print("Viewer written to %s" % (run.root / "feed.html"))


def cmd_ask(a):
    run = Run(a.run)
    path = run.root / "personas" / (a.persona + ".json")
    if not path.exists():
        die("no persona %s" % a.persona)
    p = read_json(path)
    mem = read_json(run.root / "memory" / (a.persona + ".json"), default=[])
    posts = [m for m in run.feed() if m["persona"] == a.persona]
    n = len(list((run.root / "interviews").glob(a.persona + "-*.md"))) + 1
    out = "interviews/%s-%d.md" % (a.persona, n)
    L = ["# Interview - %s (%s)" % (p["name"], p["id"]), "",
         "Answer the question below as this invented person, in their voice, from their profile, memory and what "
         "they wrote. Stay consistent with their record. Then, on a separate line starting `Out of character:`, "
         "say in one sentence what in the record supports the answer.", "",
         "Profile: %s" % p["profile"], "Cares about: %s" % ", ".join(p["cares_about"]),
         "Gets information from: %s" % p["information_diet"], "Writes like: %s" % p["voice"],
         "Stance: started at %d, now %d (conviction %d of 5)." % (p.get("stance0", p["stance"]), p["stance"], p["conviction"]), "", "Memory:"]
    L += ["- " + x for x in mem] or ["- (nothing)"]
    L += ["", "What they wrote:"] + (["- r%d %s: %s" % (m["round"], m["id"], m["text"]) for m in posts] or ["- (nothing)"])
    L += ["", "## Question", "", a.question, "", "Write the answer to `%s`." % out]
    write_text(run.root / "interviews" / ("%s-%d-packet.md" % (a.persona, n)), "\n".join(L) + "\n")
    print("Interview packet: %s  ->  %s" % (run.root / "interviews" / ("%s-%d-packet.md" % (a.persona, n)), run.root / out))
    print("Answer it yourself from the packet, or dispatch one subagent.")


def cmd_branch(a):
    run = Run(a.run)
    if run.meta["phase"] == "dispatch":
        die("finish the current round (`collect`) before branching")
    new = Path(a.new)
    if new.exists():
        die("%s already exists" % new)
    shutil.copytree(run.root, new)
    b = Run(new)
    b.meta["parent"] = str(run.root)
    b.meta["branched_at"] = run.meta["round"]
    if a.seed is not None:
        b.meta["seed"] = a.seed
    for k in list(b.meta["events"]):
        if int(k) > b.meta["round"]:
            del b.meta["events"][k]
    if b.meta["phase"] in ("report", "done") and b.meta["round"] < b.meta["rounds"]:
        b.meta["phase"] = "plan"
    b.log("branched from %s at round %d" % (run.root, run.meta["round"]))
    b.save()
    print("Branch created at %s from round %d (seed %d). Inject a different event there and continue with `plan`." % (
        new, run.meta["round"], b.meta["seed"]))


def cmd_backtest(a):
    run = Run(a.run)
    run.meta["backtest"] = {"result": a.result, "note": a.note, "at": now()}
    run.log("backtest recorded: %s - %s" % (a.result, a.note))
    run.save()
    print("Backtest recorded: %s." % a.result)


NEXT = {"world": "fill world.json from the seed material, then `world`", "cast": "`cast`",
        "castcheck": "dispatch the casting packets, then `castcheck`", "plan": "`plan` (or `inject` an event first)",
        "dispatch": "dispatch the round's packets, then `collect`", "report": "`report`",
        "done": "send report/report.md and feed.html; `ask`, `branch` or `extend` as needed"}


def cmd_status(a):
    run = Run(a.run)
    m = run.meta
    print("Run: %s" % run.root)
    print("Question: %s" % m["question"])
    print("%d personas | round %d of %d | phase %s | seed %d%s" % (
        m["personas"], m["round"], m["rounds"], m["phase"], m["seed"], (" | branch of %s" % m["parent"]) if m.get("parent") else ""))
    if m["history"]:
        print("Stance by round: " + "  ".join("%d: %+.2f" % (h["round"], h["overall"]) for h in m["history"]))
    print("Backtest: %s" % (m["backtest"]["result"] if m.get("backtest") else "none recorded"))
    print("NEXT: " + NEXT[m["phase"]])


def main():
    ap = argparse.ArgumentParser(description="Crowd Reaction Swarm state machine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("run"); p.add_argument("--question", required=True)
    p.add_argument("--personas", type=int, default=24); p.add_argument("--rounds", type=int, default=8)
    p.add_argument("--batch", type=int, default=3, help="personas per subagent packet"); p.add_argument("--seed", type=int, default=101)
    p.set_defaults(fn=cmd_init)
    for name, fn in (("world", cmd_world), ("cast", cmd_cast), ("castcheck", cmd_castcheck), ("plan", cmd_plan),
                     ("collect", cmd_collect), ("report", cmd_report), ("view", cmd_view), ("status", cmd_status)):
        p = sub.add_parser(name); p.add_argument("run"); p.set_defaults(fn=fn)
    p = sub.add_parser("inject"); p.add_argument("run"); p.add_argument("text"); p.add_argument("--round", type=int); p.set_defaults(fn=cmd_inject)
    p = sub.add_parser("extend"); p.add_argument("run"); p.add_argument("--rounds", type=int, required=True); p.set_defaults(fn=cmd_extend)
    p = sub.add_parser("ask"); p.add_argument("run"); p.add_argument("persona"); p.add_argument("question"); p.set_defaults(fn=cmd_ask)
    p = sub.add_parser("branch"); p.add_argument("run"); p.add_argument("new"); p.add_argument("--seed", type=int); p.set_defaults(fn=cmd_branch)
    p = sub.add_parser("backtest"); p.add_argument("run"); p.add_argument("--result", choices=["hit", "partial", "miss"], required=True)
    p.add_argument("--note", required=True); p.set_defaults(fn=cmd_backtest)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
