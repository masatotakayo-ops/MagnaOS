#!/usr/bin/env python3
"""L1 check: constcheck.py <constitution.md> [--quiet]. Run from anywhere; stdlib only.
Each rule quotes its source file (checked to exist there), and needs all its patterns inside ONE block
(paragraph or bullet). It checks words are present, not that the sentence means the right thing."""
import re, sys, pathlib
# id, source, verbatim quote, patterns
R = [
 ('WR1-list-open', 'C', 'first list every unfinished or unresolved decision', [r'\blist', r'(unfinished|unresolved|open) .*decision', r'go-ahead']),
 ('WR1-nobuild', 'C', 'No build on open decisions', [r'nothing is built on an open decision|no build on open decisions']),
 ('WR1-register', 'C', 'https://claude.ai/artifact/BqQ4YbXz3BPnfZhF7xjv6g', [r'BqQ4YbXz3BPnfZhF7xjv6g', r'unticked']),
 ('WR2-progress', 'C', 'keep one progress view for the whole project', [r'progress view', r'percent', r'running', r'blocked', r'waiting on a decision', r'never updated by hand']),
 ('BR-dash', 'C', 'No em dashes, no slashes', [r'no em dashes', r'no slashes', r'Oxford comma']),
 ('BR-banned', 'C', 'no banned words', [r'banned words']),
 ('BR-font', 'C', 'Inter 500 and 600, DM Mono for data', [r'Inter 500 and 600', r'DM Mono']),
 ('SO-cost', 'S', "decrease costs while making sure quality is not affected. Speed is paramount", [r'\bcost', r'quality', r'speed']),
 ('SO-scope', 'S', 'G1 to G3 now; G4 to G7 once the real server is in place', [r'G1 to G3', r'G4 to G7', r'real server']),
 ('SO-branch', 'S', 'committed and pushed to the development branch only', [r'development branch', r'never to main', r'pull requests?']),
 ('SO-autodecide', 'S', 'Only reversible technical choices may be auto-decided after 10 minutes', [r'reversible', r'10 minutes', r'product decisions']),
 ('SO-costreport', 'S', 'report measured cost per round before scaling', [r'measured cost per round', r'scal']),
 ('SO-film', 'S', 'One short narrated explainer film at the end of each run', [r'explainer film']),
 ('SO-noca', 'S', 'legal review, and do not bundle the GPL service archives', [r'NOCA', r'legal review', r'download', r'no customer step', r'adapter']),
 ('ADOPT', 'K', 'adopt first', [r'adopt(ed)? .*first|adopt first', r'public interface', r'never forked']),
 ('ASK', 'CH', 'Every app must be fully operable by asking AURORA', [r'every (feature and every )?app', r'operable by asking']),
 ('GATE', 'K', 'one safety gate', [r'every effect', r'(same|one|single) .*gate']),
]
def check(text):
    blocks = [' '.join(b.split()) for b in re.split(r'\n\s*\n|\n(?=#)|\n(?=- )', text)]
    bad = [i for i,_,_,p in R if not any(all(re.search(x,b,re.I) for x in p) for b in blocks)]
    # Spec Kit template shape
    for i, ok in [('T-title', re.search(r'^# .+ Constitution', text, re.M)),
                  ('T-principles', re.search(r'^## Core Principles', text, re.M) and len(re.findall(r'^### ', text, re.M)) >= 5),
                  ('T-sections', len(re.findall(r'^## ', text, re.M)) >= 4),
                  ('T-governance', re.search(r'^## Governance\s*\n\s*\S', text, re.M)),
                  ('T-version', re.search(r'\*\*Version\*\*: *\d.*\*\*Ratified\*\*: *\d{4}-\d\d-\d\d.*\*\*Last Amended\*\*: *\d{4}-\d\d-\d\d', text)),
                  ('T-placeholders', not re.search(r'\[[A-Z0-9_]{4,}\]', text))]:
        if not ok: bad.append(i)
    # brand in the file itself (URLs and code spans excluded)
    plain = re.sub(r'https?://\S+|`[^`]*`|<!--.*?-->', '', text, flags=re.S)
    if '\u2014' in plain: bad.append('SELF-emdash')
    if re.search(r'[A-Za-z]\s?/\s?[A-Za-z]', plain): bad.append('SELF-slash')
    return bad
def sources(run):
    run = pathlib.Path(run).resolve()
    where = {'S': run/'standing_orders.md', 'C': run.parents[1]/'CLAUDE.md', 'CH': run/'charter.md', 'K': run/'run.json'}
    return [i for i,f,q,_ in R if q.lower() not in where[f].read_text().lower()]
if __name__ == '__main__':
    if len(sys.argv) > 2 and sources(sys.argv[2]):
        print('SOURCE QUOTE NOT FOUND', sources(sys.argv[2])); sys.exit(2)
    bad = check(pathlib.Path(sys.argv[1]).read_text())
    n = len(R) + 8
    print(f'{n-len(bad)}/{n} passed; failing: {bad}')
    sys.exit(1 if bad else 0)
