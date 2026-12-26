"""Constitution contract: each rule the owner set, pinned to its section and source."""
import hashlib, re
from pathlib import Path

PATH = Path(__file__).with_name("constitution.md")
# Any edit to the file must update this pin, so no rule changes silently.
PIN = "2d82eb224a3d366cff0ebbbb1d9f0356c2bd3eec7cc4efbffc22493825d28b6b"

# (id, section heading, words that must stand in that section, source file:line, words on that line)
RULES = [
 ("operable", "I. Operable by asking (non-negotiable)", "Every feature and every app is fully operable by asking AURORA, by text and by voice.", "devtank/run1/charter.md:22", "fully operable by asking"),
 ("adopt_first", "II. Adopt first, write only the glue", "Use an adopted component through its public interfaces before writing anything.", "devtank/run1/bench/spec/architecture.md:12", "Adopt first"),
 ("no_fork", "II. Adopt first, write only the glue", "their cores are never forked.", "devtank/run1/charter.md:22", "never forked"),
 ("one_gate", "III. One safety gate for every effect", "passes the same five-question gate and policy", "devtank/run1/bench/spec/architecture.md:18", "One safety gate"),
 ("every_path", "III. One safety gate for every effect", "Every path to an effect passes the gate, including tool calls, session relays, file writes, and direct routes.", "devtank/run1/board/entries/E0030.md:5", "gate both"),
 ("test_first", "IV. Test first, evidence always", "A contract is code with a test that fails when the contract is broken.", None, None),
 ("sovereign", "V. Sovereign by default", "Data, keys, and models stay on the company's server.", "devtank/run1/charter.md:22", "Data stays on the company"),
 ("licences", "VI. Licences that allow selling", "No part may force AURORA's own code open.", "devtank/run1/charter.md:22", "without forcing AURORA"),
 ("noca_fetch", "VI. Licences that allow selling", "downloads it from its publisher automatically during setup, with no customer step, after legal review.", "devtank/run1/standing_orders.md:9", "do not bundle"),
 ("ask_first", "No build on open decisions", "first list every unfinished or unresolved decision and ask for an answer on each one. Start work only when each decision is answered or explicitly deferred.", "CLAUDE.md:7", "list every unfinished"),
 ("register", "No build on open decisions", "Any unticked item is open. New open questions are added to that list, and an item is ticked only when the owner has decided it.", "CLAUDE.md:9", "unticked item is open"),
 ("progress", "A live progress view from the start", "one progress view for the whole project updates on its own as work completes.", "CLAUDE.md:13", "updates on its own"),
 ("progress_shows", "A live progress view from the start", "It shows overall percentage complete, each phase and milestone, what is running now, what is blocked, and what is waiting on a decision.", "CLAUDE.md:15", "overall percentage"),
 ("never_stale", "A live progress view from the start", "it is never allowed to go stale.", "CLAUDE.md:21", "go stale"),
 ("cost_speed", "Standing orders", "Find practical ways to decrease costs while making sure quality is not affected. Speed is paramount.", "devtank/run1/standing_orders.md:2", "decrease costs"),
 ("scope", "Standing orders", "The current scope is gates G1 to G3", "devtank/run1/standing_orders.md:3", "G1 to G3"),
 ("branch", "Standing orders", "pushed to the development branch only, never to main", "devtank/run1/standing_orders.md:4", "never to main"),
 ("auto_decide", "Standing orders", "Only reversible technical choices may be decided automatically after 10 minutes", "devtank/run1/standing_orders.md:5", "10 minutes"),
 ("film", "Standing orders", "Each run ends with one short narrated explainer film.", "devtank/run1/standing_orders.md:7", "explainer film"),
 ("brand", "Terms and brand", "no em dashes, no slashes as punctuation, the Oxford comma, plain words, no banned words, Inter 500 and 600, and DM Mono for data.", "CLAUDE.md:28", "no banned words"),
]
BANNED = "revolutioni[sz]e|unlock|harness|groundbreaking|cutting-edge|game-changing|disruptive|seamless|supercharge|leverage"
# Spec Kit constitution template: title, core principles, two named sections or more, governance, dated version.
SHAPE = [r"\A# .+ Constitution\n", r"^## Core Principles$", r"^## Governance$",
         r"^\*\*Version\*\*: [\d.]+ \| \*\*Ratified\*\*: \d{4}-\d\d-\d\d \| \*\*Last Amended\*\*: \d{4}-\d\d-\d\d$"]

def sections(text):
    out, name = {}, None
    for line in text.splitlines():
        m = re.match(r"#{2,3} (.+)", line)
        if m: name = m[1]; out[name] = ""
        elif name: out[name] += line + "\n"
    return out

def check(text, pin=True):
    """Return the list of broken items; empty means the text keeps the contract."""
    s = sections(text)
    bad = ["rule:" + i for i, sec, words, *_ in RULES if words not in s.get(sec, "")]
    bad += ["shape:%d" % n for n, rx in enumerate(SHAPE) if not re.search(rx, text, re.M)]
    if re.search(r"\[[A-Z0-9_]{4,}\]", text): bad.append("placeholder")
    plain = re.sub(r"<[^>]*>|`[^`]*`", "", text)  # links and code are not prose
    if re.search("[\u2013\u2014]", plain): bad.append("brand:dash")
    if re.search(r"\w ?/ ?\w", plain): bad.append("brand:slash")
    if re.search(r"(?i)\b(%s)\b" % BANNED, plain): bad.append("brand:banned")
    if pin and hashlib.sha256(text.encode()).hexdigest() != PIN: bad.append("pin")
    return bad
