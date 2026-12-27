P:look=>{
 const t=s=>{ const r=look(s); return r==null?s:r; };
 const MON={Jan:'يناير',Feb:'فبراير',Mar:'مارس',Apr:'أبريل',May:'مايو',Jun:'يونيو',Jul:'يوليو',Aug:'أغسطس',Sep:'سبتمبر',Oct:'أكتوبر',Nov:'نوفمبر',Dec:'ديسمبر'};
 const DAY={Sun:'الأحد',Mon:'الاثنين',Tue:'الثلاثاء',Wed:'الأربعاء',Thu:'الخميس',Fri:'الجمعة',Sat:'السبت'};
 const REL={Today:'اليوم',Tomorrow:'غداً',Yesterday:'أمس'};
 const M='(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', W='(Sun|Mon|Tue|Wed|Thu|Fri|Sat)';
 const re=(a)=>new RegExp(a);
 return [
  [/^(Today|Tomorrow|Yesterday) (\d\d:\d\d)$/,m=>REL[m[1]]+' '+m[2]],
  [re('^'+W+' (\\d\\d:\\d\\d)$'),m=>DAY[m[1]]+' '+m[2]],
  [re('^'+W+' (\\d+) '+M+'(?: (\\d\\d:\\d\\d))?$'),m=>DAY[m[1]]+' '+m[2]+' '+MON[m[3]]+(m[4]?' '+m[4]:'')],
  [re('^'+M+' (\\d+)(?: (\\d\\d:\\d\\d))?$'),m=>(+m[2])+' '+MON[m[1]]+(m[3]?' '+m[3]:'')],
  [/^“(.+)…”$/,m=>'“'+(window.AURORA_AR_WORK.typedText(m[1])||t(m[1]))+'…”'],
  [/^Server default \((.+)\)$/,m=>'افتراضي الخادم ('+m[1]+')'],
  [/^Refused: ([\s\S]+)$/,m=>'رُفض: '+t(m[1])],
  [/^Every day at (\d\d:\d\d)$/i,m=>'كل يوم '+m[1]],
  [/^Weekdays at (\d\d:\d\d)$/i,m=>'أيام العمل '+m[1]],
  [/^Every (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) at (\d\d:\d\d)$/i,m=>'كل '+({monday:'اثنين',tuesday:'ثلاثاء',wednesday:'أربعاء',thursday:'خميس',friday:'جمعة',saturday:'سبت',sunday:'أحد'})[m[1].toLowerCase()]+' '+m[2]],
  [/^Every (\d+) hours?$/i,m=>'كل '+m[1]+' ساعة'],
  [/^(.+) runs (.+)\. Next run (.+)\.$/,m=>t(m[1])+' يعمل '+t(m[2].charAt(0).toUpperCase()+m[2].slice(1))+'. التشغيل القادم '+t(m[3])+'.'],
  [/^Reported to (.+) and (.+)$/,m=>'أُبلغ إلى '+t(m[1])+' و'+t(m[2])],
  [/^Reported to (.+)$/,m=>'أُبلغ إلى '+t(m[1])],
  [/^Last (.+)$/,m=>'آخر تشغيل '+t(m[1])],
  [/^Next run (.+)$/,m=>'التشغيل القادم '+t(m[1])],
  [/^Next (.+)$/,m=>'القادم '+t(m[1])],
  [/^(\d+) s$/,m=>m[1]+' ثانية'],
  [/^(\d+) min (\d+) s$/,m=>m[1]+' د و'+m[2]+' ث'],
  [/^(\d+) min$/,m=>m[1]+' دقيقة'],
  [/^Run (.+)$/,m=>'تشغيل: '+t(m[1])],
  [/^Runs and reports for (.+)$/,m=>'التشغيلات والتقارير: '+t(m[1])],
  [/^(Schedule|Trigger): (.+)\. Change$/,m=>(m[1]==='Schedule'?'الجدولة: ':'المشغّل: ')+t(m[2])+'. تغيير'],
  [/^(.+), (working|held for review|blocked|waiting), (.+)$/,m=>t(m[1])+'، '+({working:'يعمل','held for review':'موقوف للمراجعة',blocked:'متعثر',waiting:'في الانتظار'})[m[2]]+'، '+t(m[3])],
  [/^Step (\d+) of (\d+)$/,m=>'الخطوة '+m[1]+' من '+m[2]],
  [/^(\d+) of (\d+)$/,m=>m[1]+' من '+m[2]],
  [/^(\d+) steps?$/,m=>'عدد الخطوات: '+m[1]],
  [/^(\d+) repl(y|ies)$/,m=>'الردود: '+m[1]],
 ];}
