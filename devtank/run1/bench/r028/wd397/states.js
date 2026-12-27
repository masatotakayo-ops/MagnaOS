/* Every state of the Settings window a person can reach by its own controls. Shared by dump.js and walk.js. */
module.exports=async function(p,visit){
 const w='.win[data-id="settings"] ';
 const click=async s=>{ const l=p.locator(w+s).first(); if(!await l.count()) return false; await l.evaluate(e=>e.click()); await p.waitForTimeout(600); return true; };
 const type=async v=>{ await p.locator(w+'[data-stq]').fill(v); await p.waitForTimeout(600); };
 await visit('settings all');
 for(const s of ['device','me','desktop','workspace']){ await click('[data-st="scope"][data-v="'+s+'"]'); await visit('settings scope '+s); }
 await click('[data-st="scope"][data-v="all"]');
 await click('.st-side [data-st="hist"]'); await visit('settings history empty');
 await click('.st-side [data-st="sec"]');
 /* changes make History rows */
 await click('[data-st="tog"][data-k="me.nbanners"]'); await click('[data-st="opt"][data-k="me.text"][data-v="Large"]'); await click('[data-st="tog"][data-k="me.vread"]');
 await click('.st-side [data-st="hist"]'); await visit('settings history with rows');
 if(await click('.st-hr [data-st="undo"]')) await visit('settings history after undo');
 await click('.st-side [data-st="sec"]');
 await type('captions'); await visit('settings search results');
 await type('zzzz'); await visit('settings search none');
 await type('quiet'); await visit('settings search quiet');
 await type('retention'); await visit('settings search locked');
 await type('');
};
