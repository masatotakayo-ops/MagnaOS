#!/usr/bin/env python3
# Runs AgentVerse's widgets.svelte.ts (store code unchanged; imports and Svelte runes stubbed) in Node,
# feeding it a saved settings document that holds an AURORA widget type, then evaluates the header
# expression of Widgets.svelte:44 (WIDGETS[w.type].title) for every item. The Svelte component is not rendered.
import pathlib, re, subprocess, tempfile, sys
src = pathlib.Path(sys.argv[1]).read_text()
body = re.sub(r"^import .*$", "", src, flags=re.M)
stub = """
const $state:any = (x:any)=>x; $state.snapshot=(x:any)=>structuredClone(x);
const $derived:any = {by:(f:any)=>f()};
const saved = {widgets:{desktop:[
 {id:'w-c',type:'clock',x:0,y:0,w:260,h:140,config:{}},
 {id:'w-a',type:'aurora.ledger',x:0,y:200,w:300,h:200,config:{}}]}};
const api = {desktopSettings:async()=>structuredClone(saved), putDesktopSettings:async()=>{}};
const deviceClass=()=>'desktop'; const wm={workArea:()=>({w:1440,h:860})};
(globalThis as any).localStorage={getItem:()=>null,setItem:()=>{}};
(globalThis as any).innerWidth=1440;
"""
tail = """
setTimeout(()=>{
 console.log('catalog types:', Object.keys(WIDGETS).join(','));
 console.log('items loaded from settings:', widgets.items.map(w=>w.type).join(','));
 for (const w of widgets.items) { try { console.log('header', w.type, '->', WIDGETS[w.type].title); }
   catch (e:any) { console.log('header', w.type, '-> THROWS', e.constructor.name, e.message); } }
},50);
"""
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d, "w.ts"); f.write_text(stub + body + tail)
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", str(f)], capture_output=True, text=True, timeout=60)
    print(r.stdout, end=""); print(r.stderr[-800:], end="")
    sys.exit(r.returncode)
