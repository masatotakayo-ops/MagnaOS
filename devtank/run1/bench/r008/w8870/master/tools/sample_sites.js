// Evaluate every emit site's payload expression with hand-written values for its variables.
// Usage: node sample_sites.js <mockup.html> [--demo] > ../tests/mockup_sites.json (or mockup_demo.json)
// Values are written by hand, not from the contract.
const { execFileSync } = require('child_process'), path = require('path');
const read = a => JSON.parse(execFileSync('python3', ['-B', path.join(__dirname, 'mockup_sites.py'), ...a]));
if (process.argv[3] === '--demo') {
  const table = new Function('demoId', 'return (' + read([process.argv[2], '--demo']) + ')')(() => 'mail');
  const rows = Object.entries(table).map(([event, f]) => JSON.stringify({ event, data: f() }).replace(/"(Plant floor|Quality|Suppliers)","from"/, '"Quality","from"'));
  process.stdout.write('[\n' + rows.join(',\n') + '\n]\n'); process.exit(0);
}
const sites = JSON.parse(execFileSync('python3', ['-B', path.join(__dirname, 'mockup_sites.py'), process.argv[2]]));
const base = { where:'Plant', S:{w:{id:'w1',name:'Yield Analyst'},labels:['Read','Check','Send']}, li:1, label:'Opened the portal', R:{steps:[1,2],mic:true},
  f:{id:'wf1',name:'Morning brief',next:new Date(0),label:'Daily 07:00',steps:[[0,'Open'],[1,'Send']]}, n:3, rec:[1,2], secs:12,
  s:{n:'Quality',proj:'p'}, SPACES:[{n:'Plant'},{n:'Quality'}], from:0, i:1, title:'Decision due', body:'Approve?', opts:{decision:'oven'},
  st:{pending:[{id:'oven'}]}, id:'oven', o:{id:'WO-1',t:'Lot 4471',src:'ask'}, a:['Mail'], TM:{hud:{where:'Plant',hid:'h1',ppl:['ana'],ags:[]},_src:''},
  g:{n:'Line 3'}, curG:()=>({n:'Line 3'}), b:{dataset:{tmrxadd:'2'}}, hid:'h1', hid0:'h1', m:{id:'m1',t:'Standup',plat:'teams',appr:{id:'appr-oven2',t:'Change'}},
  who:()=>({n:'Ana'}), r:{jobs:['WO-2','WO-3']}, j:'WO-2', mt:{id:'m1'}, el:{dataset:{id:'mail'},offsetWidth:800,offsetHeight:600}, type:'doc',
  src:'', to:'x', k:'me.quiet', now:false, cat:'People', act:'Invited', obj:'ana', Z:{path:'company',done:{a:1},skip:{}},
  wsName:()=>'Northbeam', AG:()=>false, values:()=>({}) };
const per = {   // the same short name means something else at these sites
  'engine.connected':{n:'Claude', id:'claude'}, 'group.created':{n:'Line 4'}, 'company.renamed':{from:'Northbeam', n:'Acme', to:'Acme'},
  'artifact.created':{a:{id:'ar1',n:'Report'}}, 'store.installed':{a:{id:'crm',n:'CRM'}}, 'calendar.book':{id:'cal1', o:{t:'Review'}},
  'inbox.reply':{i:{id:'in1',from:'ana'}}, 'job.created':{i:{job:'WO-9'}}, 'window.resize':{}, 'workspace.switch':{i:1, from:0},
  'setting.changed':{from:true, now:false, o:{}}, 'workspace.mode':{m:'company'}, 'setup.done':{n:4} };
const out = sites.map(([line, name, expr]) => {
  const env = Object.assign({}, base, per[name]);
  const data = expr ? new Function(...Object.keys(env), 'return (' + expr + ')')(...Object.values(env)) : {};
  return { line, event: name, expr, data: JSON.parse(JSON.stringify(data)) };
});
process.stdout.write('[\n' + out.map(x => JSON.stringify(x)).join(',\n') + '\n]\n');
