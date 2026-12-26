"""Extract each desktop agent's tool list from source, with the acting line for every tool.
usage: python3 -B toolcheck.py [BENCH] [ARCH.md]   exit 1 on any broken chain.
A chain is source evidence, not a run. Misses dead branches and early returns (see --selftest)."""
import re, sys, json, shutil, tempfile, pathlib
F = {
 'relay': 'skyfall/swift/Sources/SkyfallSession/AgentRelay.swift',
 'link': 'skyfall/swift/Sources/SkyfallSession/AgentLink.swift',
 'task': 'skyfall/swift/Sources/SkyfallSession/AgentTask.swift',
 'mcp': 'freefall/src/freefall/mcp/__init__.py',
 'sess': 'freefall/src/freefall/server/session.py',
 'proto': 'freefall/protocol/freefall-protocol.v1.json'}

def lines(b, k): return (b / F[k]).read_text().split('\n')
def code(s): s = s.strip(); return bool(s) and not s.startswith(('//', '#', '"""')) and s not in ('{', '}', '};')

def block(L, start, stop):
    """line numbers (1-based) from start up to the first later line matching stop"""
    for i in range(start, len(L)):
        if re.match(stop, L[i]): return range(start + 1, i + 1)
    return range(start + 1, len(L) + 1)

def case_line(L, rng, name, pat):
    """(case line, first real body line) for a switch arm naming `name`, else None"""
    for n in rng:
        s = L[n-1]
        m = re.match(pat, s)
        if m and name in re.findall(r'\.?"?(\w+)"?', m.group(1)):
            ind = len(s) - len(s.lstrip())
            for j in range(n, len(L)):
                t = L[j]
                if not t.strip() or t.strip().startswith(('//', '#')): continue
                if len(t) - len(t.lstrip()) <= ind: return None      # empty arm
                return (n, j + 1)
    return None

def skyfall(b):
    R, K, T = lines(b, 'relay'), lines(b, 'link'), lines(b, 'task')
    decl = {}
    for i, s in enumerate(R):
        if re.match(r'\s*tool\($', s):
            m = re.match(r'\s*"(\w+)",', R[i+1])
        else:
            m = re.match(r'\s*tool\("(\w+)",', s)
        if m:
            tail = '\n'.join(R[i:i+90]); ro = re.search(r'readOnly: (true|false)', tail)
            decl[m.group(1)] = (i + 1, ro.group(1) == 'true' if ro else None)
    enum = next((i+1 for i, s in enumerate(K) if re.search(r'enum Tool:', s) and code(s)), None)
    cases = re.findall(r'\b\w+\b', K[enum-1].split('case', 1)[1].split('}')[0]) if enum else []
    ans = next(i for i, s in enumerate(T) if 'func answer(_ call: AgentCall' in s)
    stp = next(i for i, s in enumerate(T) if 'func step(for call: AgentCall' in s)
    a_rng, s_rng = block(T, ans, r'    }\s*$'), block(T, stp, r'    }\s*$')
    out, bad = {}, []
    for name, (ln, ro) in decl.items():
        h = case_line(T, a_rng, name, r'\s*case (\.[\w, .]+):')
        p = case_line(T, s_rng, name, r'\s*case (\.[\w, .]+):') if name not in ('look', 'screenshot', 'stop') else ()
        if name not in cases: bad.append(f'skyfall {name}: not in AgentCall.Tool')
        if not h: bad.append(f'skyfall {name}: no acting arm in answer()')
        if p is None: bad.append(f'skyfall {name}: no planned step in step(for:)')
        out[name] = dict(declared=f"{F['relay']}:{ln}", read_only=ro, handled=h and f"{F['task']}:{h[0]}",
                         step=(f"{F['task']}:{p[0]}" if p else None))
    for name in cases:
        if name != 'connect' and name not in decl: bad.append(f'skyfall {name}: in enum, not offered in tools/list')
    return out, bad

def freefall(b):
    M, S = lines(b, 'mcp'), lines(b, 'sess')
    start = next(i for i, s in enumerate(S) if re.match(r'\s*async def call\(self, op', s))
    rng = block(S, start + 1, r'    (async )?def |class ')
    out, bad = {}, []
    for i, s in enumerate(M):
        if s.strip() != '@m.tool()': continue
        name = re.search(r'def (\w+)\(', M[i+1]).group(1)
        call = None
        for j in range(i + 2, len(M)):
            if M[j].strip() == '@m.tool()' or M[j].strip() == 'return m': break
            m = re.search(r'bridge\.call\("(\w+)"', M[j])
            if m and code(M[j]): call = (j + 1, m.group(1)); break
        h = call and case_line(S, rng, call[1], r'\s*case ("[^:]+"):')
        if not call: bad.append(f'freefall {name}: no bridge.call')
        elif not h: bad.append(f'freefall {name}: no case "{call[1]}" in Session.call')
        out[name] = dict(declared=f"{F['mcp']}:{i+2}", op=call and call[1], calls=call and f"{F['mcp']}:{call[0]}",
                         handled=h and f"{F['sess']}:{h[0]}")
    return out, bad

def envelope(b):
    L = lines(b, 'proto'); d = json.loads('\n'.join(L))['$defs']
    ev = d['Envelope']['properties']['type']['enum']
    dirs = {}
    for v in d.values():
        for e in v.get('x-events', []): dirs[e] = v.get('x-direction')
    bad = [f'envelope {e}: no payload schema' for e in ev if e not in dirs]
    at = next(i+1 for i, s in enumerate(L) if '"Envelope": {' in s)
    return dict(at=f"{F['proto']}:{at}", types=len(ev), to_brain=sum(dirs.get(e) == 'client-to-brain' for e in ev),
                to_client=sum(dirs.get(e) == 'brain-to-client' for e in ev), names=ev), bad

def claim(arch, sk):
    for n, s in enumerate(open(arch).read().split('\n'), 1):
        m = re.search(r'its MCP tools \(([^)]*)\)', s)
        if m:
            said = [w.strip() for w in m.group(1).split(',')]
            return dict(line=n, said=said, not_in_source=sorted(set(said) - set(sk)), not_in_doc=sorted(set(sk) - set(said)))

def run(b):
    sk, b1 = skyfall(b); ff, b2 = freefall(b); en, b3 = envelope(b)
    return sk, ff, en, b1 + b2 + b3

PLANTS = [  # (label, file key, old, new, expected caught)
 ('skyfall tool removed from tools/list', 'relay', '"drag", "Draw or drag",', 'drag, "Draw or drag",', True),
 ('skyfall enum case removed', 'link', 'press, scroll, drag,', 'press, scroll,', True),
 ('skyfall handler arm dropped', 'task', 'case .screenshot:\n            guard', 'case .screenshotX:\n            guard', True),
 ('skyfall planned step dropped', 'task', 'case .drag:\n            guard', 'case .dragX:\n            guard', True),
 ('skyfall handler only in a comment', 'task', 'case .stop:\n            return', '// case .stop:\n            return', True),
 ('freefall op has no Session case', 'sess', 'case "decide":', 'case "decidex":', True),
 ('freefall bridge.call commented out', 'mcp', 'return await bridge.call("stop")', '# return await bridge.call("stop")\n        return {}', True),
 ('envelope type without schema', 'proto', '"live.activity", "ax.query"', '"live.activity", "ax.query", "ghost.event"', True),
 ('MISS early return before the act', 'task', 'case .stop:\n            return', 'case .stop:\n            return AgentReply("")\n            return', False),
 ('MISS dead branch around bridge.call', 'mcp', 'return await bridge.call("stop")', 'if False:\n            return await bridge.call("stop")', False),
]

def selftest(bench):
    ok = 0
    for label, k, old, new, want in PLANTS:
        t = pathlib.Path(tempfile.mkdtemp())
        for f in F.values():
            (t / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(bench / f, t / f)
        src = (t / F[k]).read_text(); assert old in src, label
        (t / F[k]).write_text(src.replace(old, new, 1))
        got = bool(run(t)[3]); shutil.rmtree(t)
        ok += got == want
        print(f"{'caught' if got else 'missed'}  {label}")
    print(f'selftest {ok} of {len(PLANTS)} as expected (2 are known misses)')

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--selftest']
    bench = pathlib.Path(args[0] if args else '/tmp/claude-0/s/810509977660/bench')
    arch = args[1] if len(args) > 1 else pathlib.Path(__file__).resolve().parents[2] / 'spec/architecture.md'
    if '--selftest' in sys.argv: selftest(bench); sys.exit()
    sk, ff, en, bad = run(bench)
    print(f'SKYFALL {len(sk)} tools (MCP over stdio)')
    for n, v in sk.items(): print(f"  {n:10} {'read' if v['read_only'] else 'ACT ':4} declared {v['declared'].split('/')[-1]}  handled {v['handled'] and v['handled'].split('/')[-1]}  step {v['step'] and v['step'].split(':')[-1]}")
    print(f'FREEFALL {len(ff)} MCP tools')
    for n, v in ff.items(): print(f"  {n:22} op {v['op']:11} declared {v['declared'].split('/')[-1]}  handled {v['handled'] and v['handled'].split('/')[-1]}")
    print(f"ENVELOPE {en['types']} event types ({en['to_brain']} client-to-brain, {en['to_client']} brain-to-client) at {en['at']}")
    c = claim(arch, sk)
    print(f"DOC architecture.md:{c['line']} lists {len(c['said'])} Skyfall tools; in source but not listed {c['not_in_doc']}; listed but not in source {c['not_in_source']}")
    json.dump(dict(skyfall=sk, freefall=ff, envelope=en, broken=bad), open(pathlib.Path(__file__).with_name('tools.json'), 'w'), indent=1)
    print(f'broken chains: {len(bad)}'); [print(' ', x) for x in bad]
    sys.exit(1 if bad else 0)
