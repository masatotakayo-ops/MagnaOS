"""Shared helpers: cut a function or item out of a clone verbatim (brace matched, strings and comments skipped)."""
import re, pathlib
B = pathlib.Path('/tmp/claude-0/s/810509977660/bench')
AV = B/'AgentVerse-OS'
TOK = re.compile(r'//[^\n]*|/\*.*?\*/|r#*"[^"]*"#*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])\'|`[^`]*`|[{}]', re.S)
def src(p): return pathlib.Path(p).read_text()
def item(path, head):
    """Return (line, text) of the first item whose header matches regex `head`, through its closing brace."""
    s = src(path); m = re.search(head, s, re.M)
    if not m: return None
    depth = 0; started = False
    for t in TOK.finditer(s, m.start()):
        if t.group() == '{': depth += 1; started = True
        elif t.group() == '}':
            depth -= 1
            if started and depth == 0:
                return s[:m.start()].count('\n') + 1, s[m.start():t.end()]
    return None
def fn(path, name):
    return item(path, r'^[ \t]*(?:pub(?:\([a-z]+\))? )?(?:async )?fn %s\b' % name)
def grepn(path, rx):
    return [i+1 for i, l in enumerate(src(path).splitlines()) if re.search(rx, l)]
