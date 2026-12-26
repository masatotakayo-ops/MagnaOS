"""Run inside the slice service by deploy/outage_check.sh: a send approved while Buzz is stopped.
  hold           leave a plant job held at its send; prints RELAY <messages on the relay>
  down           approve twice with the relay away: both times it must stay held with a Decide item
  back <count>   approve with the relay back: done, and exactly one new message"""
import sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import STORY, approve, check, clear, core, need, relay, start, state, story

def on_relay():
    return len(relay("plant")[1])

def held_send(st):
    need(st["job"]["state"] == "held" and len(st["open"]) == 1 and st["decide"][st["open"][0]]["kind"] == "send",
         (st["job"], [st["decide"][i]["title"] for i in st["open"]]))
    return st["open"][0]

def hold():
    st = state("plant")
    for i in st["open"]:
        if st["decide"][i]["job"] is None and st["decide"][i]["title"].startswith("Set up the group"):
            need(approve("plant", i, "ada")[0] == 200, "group set-up")
    clear("plant")
    job, item = start("plant")
    need(approve("plant", item, "lena")[0] == 200, "start")
    held_send(state("plant"))
    print("RELAY %d" % on_relay())
    return "%s is held at its send" % job

def down():
    sent, seen = state("plant")["sent"], []
    for _ in range(2):
        item = held_send(state("plant"))
        code, out = approve("plant", item, "lena")
        st = state("plant")
        need(code == 503, (code, out))
        need(held_send(st) != item and st["sent"] == sent and st["chain_ok"], (st["job"], st["open"]))
        seen.append("%s answered %d" % (item, code))
    return "%s; still held with a new Decide item, nothing sent" % ", ".join(seen)

def back(before):
    code, out = approve("plant", held_send(state("plant")), "lena")
    st = state("plant")
    need(code == 200 and st["job"]["state"] == "done" and not st["open"] and st["chain_ok"], (code, out, st["job"]))
    need(on_relay() == before + 1, ("relay messages", before, on_relay()))
    return "done; the relay went from %d to %d messages" % (before, before + 1)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "hold":
        check("a job is held at its send", hold)
    elif mode == "down":
        check("approved while Buzz is stopped: held again, nothing lost", down)
    else:
        check("Buzz back: the send completes exactly once", lambda: back(int(sys.argv[2])))
    print("PROBE-END")
