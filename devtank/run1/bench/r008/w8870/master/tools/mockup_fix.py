"""Make the mockup emit what the event contract requires. Usage: mockup_fix.py <mockup.html>  (edits in place)
Each (old, new, count) must match exactly count times, or nothing is written. Line numbers do not move."""
import sys
FIXES = [
  # job.created: the job number is the id; one event per job
  ("AUR.emit('job.created',{wo:i.job,from:'inbox'})", "AUR.emit('job.created',{id:i.job,from:'inbox'})", 1),
  ("AUR.emit('job.created',{from:'meeting',n:r.jobs.length})", "r.jobs.forEach(j=>AUR.emit('job.created',{id:j,from:'meeting'}))", 1),
  # decision.needed: only a toast that names its decision is a decision
  ("const dec=!!(opts.action&&!/^undo$/i.test(opts.action)), q=quietNow()", "const dec=!!opts.decision, q=quietNow()", 1),
  ("AUR.emit('decision.needed',{title,body,source:'toast'})", "AUR.emit('decision.needed',{id:opts.decision,title,body,source:'toast'})", 1),
  ("{action:'Review',run:()=>open('decide')});\n  const d=", "{action:'Review',decision:'demo',run:()=>open('decide')});\n  const d=", 1),
  ("{icon:'bell',action:'Review',run:()=>{ st.dsel='evo'", "{icon:'bell',action:'Review',decision:'evo',run:()=>{ st.dsel='evo'", 1),
  ("{icon:'wt_lock',life:9000,action:'Allow once',", "{icon:'wt_lock',life:9000,action:'Allow once',decision:'wt-'+idx,", 1),
  ("Approve the oven zone 5 change on Line 3?',{action:'Review',", "Approve the oven zone 5 change on Line 3?',{action:'Review',decision:'oven',", 1),
  # decision.done by reaction: each approval card has an id
  ("appr:{t:'Change the oven 2 setpoint',", "appr:{id:'appr-oven2',t:'Change the oven 2 setpoint',", 1),
  ("appr:{t:'Post the freight accrual',", "appr:{id:'appr-freight',t:'Post the freight accrual',", 1),
  ("appr:{t:'Schedule the weekly digest',", "appr:{id:'appr-digest',t:'Schedule the weekly digest',", 1),
  ("AUR.emit('decision.done',{name:m.appr.t,by:'reaction'})", "AUR.emit('decision.done',{id:m.appr.id,outcome:'approved',name:m.appr.t,by:'reaction'})", 1),
  # reaction.add: which group, which message, which reaction
  ("AUR.emit('reaction.add',{})", "AUR.emit('reaction.add',{group:curG().n,index:+b.dataset.tmrxadd,kind:'thumb'})", 1),
  # demo events that sent part of a payload, or nothing
  ("'record.step':()=>({label:'Opened the supplier portal'})", "'record.step':()=>({label:'Opened the supplier portal',index:1})", 1),
  ("'record.blocked':()=>({reason:'A password field was skipped'})", "'record.blocked':()=>({reason:'A password field was skipped',label:'Password'})", 1),
  ("'workflow.created':()=>({id:'wf-demo',name:'Morning yield brief'})", "'workflow.created':()=>({id:'wf-demo',name:'Morning yield brief',steps:['Read','Send']})", 1),
  ("'workflow.scheduled':()=>({id:'wf-demo',when:'Weekdays at 07:00'})", "'workflow.scheduled':()=>({id:'wf-demo',when:'Weekdays at 07:00',next:null})", 1),
  ("'workflow.run':()=>({id:'wf-demo'})", "'workflow.run':()=>({id:'wf-demo',name:'Morning yield brief'})", 1),
  ("'workspace.switch':()=>({name:['Plant floor','Quality','Suppliers'][Math.floor(Math.random()*3)]})", "'workspace.switch':()=>({name:['Plant floor','Quality','Suppliers'][Math.floor(Math.random()*3)],from:'Plant floor',index:1})", 1),
  ("'record.start':()=>({}),", "'record.start':()=>({at:Date.now()}),", 1),
  ("'record.stop':()=>({}),", "'record.stop':()=>({steps:3}),", 1),
]
def fix(text):
    for old, new, n in FIXES:
        if text.count(old) != n:
            raise SystemExit("mockup_fix: expected %d of %r, found %d" % (n, old, text.count(old)))
        text = text.replace(old, new)
    return text
if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f: t = f.read()
    with open(sys.argv[1], "w", newline="") as f: f.write(fix(t))
