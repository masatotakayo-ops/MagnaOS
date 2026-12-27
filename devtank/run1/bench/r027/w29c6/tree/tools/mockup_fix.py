#!/usr/bin/env python3
"""Corrections to the mockup so every emit fits the event contract. Safe to run twice.
Usage: mockup_fix.py <mockup.html> <out.html>"""
import sys
FIXES = [
 # a job always has an id
 ("AUR.emit('job.created',{wo:i.job,from:'inbox'});", "AUR.emit('job.created',{id:i.job,from:'inbox'});"),
 ("AUR.emit('job.created',{from:'meeting',n:r.jobs.length});",
  "r.jobs.forEach(j=>AUR.emit('job.created',{id:j,from:'meeting'}));"),
 # a notice is not a decision: only the pending list raises decision.needed
 ("if(dec){ lastDec=Date.now(); AUR.emit('decision.needed',{title,body,source:'toast'}); } return el; };", "return el; };"),
 # an approval by reaction names the decision and its outcome
 ("AUR.emit('decision.done',{name:m.appr.t,by:'reaction'});",
  "AUR.emit('decision.done',{id:m.appr.id||'appr-'+curG().id+'-'+curG().msgs.indexOf(m),outcome:'approved',name:m.appr.t,by:'reaction'});"),
 # a reaction says what it is on
 ("AUR.emit('reaction.add',{});", "AUR.emit('reaction.add',{id:curG().id+'-'+b.dataset.tmrxadd,emoji:'thumb'});"),
 # demo events carry the same fields as real ones
 ("'record.start':()=>({}),", "'record.start':()=>({at:Date.now()}),"),
 ("'record.stop':()=>({}),", "'record.stop':()=>({steps:4}),"),
]

def fix(text):
    for old, new in FIXES:
        if text.count(old) == 1:
            text = text.replace(old, new)
        elif new not in text or (old in text and old not in new):
            raise SystemExit("mockup changed, fix does not apply: " + old[:60])
    return text

if __name__ == "__main__":
    open(sys.argv[2], "w").write(fix(open(sys.argv[1]).read()))
