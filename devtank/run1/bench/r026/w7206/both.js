// The probe twice on one stack: this tree, then the slice alone restarted from the unchanged base.
const cp=require('child_process'), fs=require('fs'); const run=t=>{ console.log('## '+t); try{ process.stdout.write(cp.execSync('node '+__dirname+'/backing.js',{env:Object.assign({},process.env),timeout:120000}).toString()); }catch(e){ process.stdout.write(String(e.stdout||e)); } };
run('changed tree (master/)');
const B=__dirname+'/base/deploy', P=process.env.PROJECT; fs.copyFileSync(process.env.DEPLOY+'/.env',B+'/.env');
try{ cp.execSync(`docker compose -p ${P} -f ${B}/compose.yaml --env-file ${B}/.env up -d --wait --no-deps slice`,{stdio:'pipe',timeout:150000});
 process.env.DEPLOY=B; run('unchanged E0130 (base/)'); } finally{ fs.unlinkSync(B+'/.env'); }
