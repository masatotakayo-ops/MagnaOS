/* English and Arabic, one translator, at the display. The server and the Ledger keep English.
   The law: the page shows (a) text a person or an agent wrote, marked data-user and never translated, or
   (b) AURORA's own words, looked up in the closed lists below. A word of AURORA's that is in neither list
   stays in English on screen, where the check counts it. Switching back restores the exact English text.
   One switch: the button in the top bar and on the sign-in page; the choice is kept in this browser. */
(function(){
 const D={
  /* sign-in */
  'Sign in to AURORA':'تسجيل الدخول إلى AURORA','User name':'اسم المستخدم','Password':'كلمة المرور','Sign in':'دخول',
  'sign-in refused: the user name or password is wrong':'رُفض الدخول: اسم المستخدم أو كلمة المرور غير صحيحة',
  'sign-in refused: the sign-in has ended, sign in again':'رُفض الدخول: انتهت الجلسة، سجّل الدخول من جديد',
  /* the welcome gate */
  'Human Ambition':'طموح الإنسان','AI Amplified':'يضاعفه الذكاء الاصطناعي','Your intelligence, at home and at work. A complete AI operating system where your apps, agents, and data live together, run on your own ground, and wake each day under the skies you call home.':'ذكاؤك في البيت والعمل. نظام تشغيل ذكي متكامل تعيش فيه تطبيقاتك ووكلاؤك وبياناتك معاً، وتعمل على أرضك، وتستيقظ كل يوم تحت سماء بلدك.',
  'Enter AURORA OS':'ادخل إلى AURORA OS','or sign in with your organization':'أو سجّل الدخول بحساب مؤسستك','Continue with Microsoft':'المتابعة عبر Microsoft','Continue with Google':'المتابعة عبر Google','Sign in with email':'الدخول بالبريد','Use a passkey':'استخدم مفتاح مرور',
  'Single sign-on is managed by your organization,':'الدخول الموحد تديره مؤسستك،','Sign in to a different organization':'الدخول إلى مؤسسة أخرى',
  /* top bar and dock */
  'Search or ask':'ابحث أو اسأل','Desktop: Plant. Switch':'سطح المكتب: Plant. تبديل','Switch desktop':'تبديل سطح المكتب','Search and commands':'البحث والأوامر',
  'Pro mode, switch to Simple':'الوضع الاحترافي، انتقل إلى البسيط','Simple mode, switch to Pro':'الوضع البسيط، انتقل إلى الاحترافي','Time of day':'وقت اليوم','Time of day: Follow the clock':'وقت اليوم: اتبع الساعة',
  'Follow the clock':'اتبع الساعة','Dawn':'الفجر','Day':'النهار','Dusk':'الغسق','Night':'الليل','Add a widget':'إضافة أداة','Widgets':'الأدوات','Notifications':'الإشعارات','Clear all':'مسح الكل',
  'Sound on':'الصوت يعمل','Sound off':'الصوت متوقف','Log off':'تسجيل الخروج','Command bar':'شريط الأوامر','Ask AURORA':'اسأل AURORA','App Store':'متجر التطبيقات','Settings':'الإعدادات','Dock':'شريط التطبيقات',
  /* Ask panel */
  'AURORA Assistant':'مساعد AURORA','Ask AURORA anything':'اسأل AURORA عن أي شيء','All quiet':'كل شيء هادئ','Live':'مباشر','On my screen':'على شاشتي','Teach':'علّم','Chat':'المحادثة','Chat settings':'إعدادات المحادثة',
  'Minimise chat':'تصغير المحادثة','Open Live':'فتح المباشر','Open Decide':'فتح القرارات','Add a file':'إضافة ملف','Teach AURORA a task':'علّم AURORA مهمة','Teach AURORA a task by doing it':'علّم AURORA مهمة بتنفيذها أمامه','Dictate':'إملاء','Send':'إرسال',
  'Pick how AURORA works on your screen':'اختر كيف يعمل AURORA على شاشتك',
  /* window frame and side list */
  'AURORA':'AURORA','Now':'الآن','List':'قائمة','Board':'لوحة','Show as':'طريقة العرض','Minimise':'تصغير','Maximise':'تكبير','Close':'إغلاق',
  'Main':'الرئيسية','Ask':'اسأل','Inbox':'الوارد','Decide':'القرارات','Artifacts':'المخرجات','People':'الأشخاص','Agents':'الوكلاء','Groups':'المجموعات','Meetings':'الاجتماعات','Calendar':'التقويم','Activity':'النشاط',
  'Scheduled':'المجدولة','Done':'المنجزة','Improved':'التحسينات','Desktop':'سطح المكتب','Projects':'المشاريع','Files':'الملفات','Teach a task':'علّم مهمة',
  /* Work */
  'Work':'العمل','Every job on this desktop':'كل المهام على سطح المكتب هذا','job on this desktop':'مهمة على سطح المكتب هذا','jobs on this desktop':'مهام على سطح المكتب هذا','Ledger':'السجل','Nothing here':'لا شيء هنا',
  'Queued':'في الانتظار','Waiting':'بانتظار قرار','Waiting on you':'بانتظارك','Running':'قيد التنفيذ','Held':'موقوفة','Replan':'إعادة تخطيط','Failed':'فشلت','Cancelled':'أُلغيت',
  'Waits for a decision.':'بانتظار قرار.','Asked by':'بطلب من','of':'من','Asking the model.':'جارٍ سؤال النموذج.','Replan: the checker could not confirm the result.':'إعادة تخطيط: لم يتمكن المدقق من تأكيد النتيجة.','source facts present: True':'حقائق المصدر موجودة: نعم',
  /* Decide */
  'Everything waiting on you':'كل ما ينتظرك','Approve':'موافقة','Reject':'رفض','Refuse only.':'الرفض فقط.','Decided':'تم البت فيها','Nothing waits on you':'لا شيء ينتظرك','Nothing decided yet':'لم يُبت في شيء بعد',
  'Waiting on others':'بانتظار غيرك','Only the asker or an admin can decide this.':'لا يبت في هذا إلا صاحب الطلب أو مسؤول.',', job':'، المهمة',', owner':'، صاحب الطلب','by':'بواسطة',
  'approved':'تمت الموافقة','denied':'رُفض','Start the worker:':'بدء العامل:','Worker asks:':'العامل يطلب:','The worker wants to use:':'العامل يريد استخدام:',
  /* Ledger */
  'Spend and the signed record':'الإنفاق والسجل الموقّع','spent':'أُنفقت','No desktop budget is set.':'لا توجد ميزانية محددة لسطح المكتب.','Every signature verifies.':'كل التواقيع سليمة.','The signed record does not verify.':'السجل الموقّع غير سليم.',
  'No desktop budget is set. Every signature verifies.':'لا توجد ميزانية محددة لسطح المكتب. كل التواقيع سليمة.','Desktop budget':'ميزانية سطح المكتب','. Every signature verifies.':'. كل التواقيع سليمة.',
  'Spend by job':'الإنفاق حسب المهمة','No jobs yet':'لا مهام بعد','Signed entries, newest first':'القيود الموقّعة، الأحدث أولاً','Head':'رأس السلسلة','stands in':'بديل مؤقت','run':'تشغيل','post':'نشر',
  'approve.refused':'رفض الموافقة','Reading from the service.':'جارٍ القراءة من الخدمة.','The service cannot be reached.':'تعذر الوصول إلى الخدمة.','The service cannot be reached. Showing the last answer.':'تعذر الوصول إلى الخدمة. تُعرض آخر إجابة.',
  'needs you':'بحاجة إليك','AURORA refused':'رفض AURORA','Budget set':'حُددت الميزانية',
  /* the Ask window */
  'Ask anything about the plant. Your team works in the Fabline workspace and answers here, with the evidence it used.':'اسأل عن أي شيء يخص المصنع. يعمل فريقك في مساحة عمل Fabline ويجيب هنا مع الأدلة التي استخدمها.',
  'Why did Line 3 yield drop?':'لماذا انخفض إنتاج الخط 3؟','Write the weekly plant report':'اكتب تقرير المصنع الأسبوعي','Find a second solder paste supplier':'ابحث عن مورّد ثانٍ لمعجون اللحام','What changed on Line 2 this week?':'ما الذي تغير في الخط 2 هذا الأسبوع؟',
  'Ask your team for anything':'اطلب من فريقك أي شيء','Ask your team':'اطلب من فريقك','Model':'النموذج','Project':'المشروع','No project':'بلا مشروع','Engine':'المحرك','Simple chat':'محادثة بسيطة','MCP and skills':'بروتوكول الأدوات والمهارات','Conversations':'المحادثات'
 };
 /* Ledger entry types: a closed list (aurora_contracts/data/events.json). */
 Object.assign(D,{'admin.action':'إجراء إداري','airgap.off':'إيقاف العزل','airgap.on':'تشغيل العزل','artifact.created':'إنشاء مخرج','budget.warn':'تنبيه ميزانية','calendar.book':'حجز موعد','company.renamed':'تغيير اسم المؤسسة',
  'decision.done':'تم القرار','decision.needed':'مطلوب قرار','engine.connected':'ربط محرك','group.created':'إنشاء مجموعة','huddle.end':'انتهاء لقاء','huddle.start':'بدء لقاء','inbox.reply':'رد في الوارد',
  'job.cancelled':'إلغاء مهمة','job.created':'إنشاء مهمة','job.failed':'فشل مهمة','meeting.end':'انتهاء اجتماع','meeting.join':'دخول اجتماع','meeting.notetaker':'مدوّن الاجتماع','message.post':'نشر رسالة','policy.block':'منع بالسياسة',
  'reaction.add':'إضافة تفاعل','record.blocked':'منع التسجيل','record.discard':'حذف التسجيل','record.mic':'ميكروفون التسجيل','record.start':'بدء التسجيل','record.step':'خطوة مسجلة','record.stop':'إيقاف التسجيل',
  'setting.changed':'تغيير إعداد','setup.done':'اكتمل الإعداد','store.installed':'تثبيت من المتجر','verify.fail':'فشل التحقق','verify.pass':'نجح التحقق','window.resize':'تغيير حجم نافذة','work.started':'بدء العمل',
  'worker.click':'نقرة العامل','worker.done':'أنهى العامل','worker.handback':'أعاد العامل المهمة','worker.held':'أُوقف العامل','worker.released':'أُطلق العامل','worker.started':'بدأ العامل','worker.step':'خطوة العامل','worker.takeover':'تولى شخص المهمة',
  'workflow.created':'إنشاء سير عمل','workflow.run':'تشغيل سير عمل','workflow.scheduled':'جدولة سير عمل','workspace.mode':'وضع مساحة العمل','workspace.switch':'تبديل مساحة العمل'});
 /* Ledger words for the group and meeting acts */
 Object.assign(D,{'agent invited':'دُعي الوكيل','started':'بدأ','answered':'أجاب','asked':'سُئل','add_member':'إضافة عضو','create_group':'إنشاء المجموعة','setup_group':'إعداد المجموعة','restored':'استُعيد','finished':'اكتمل'});
 const MON={Jan:'يناير',Feb:'فبراير',Mar:'مارس',Apr:'أبريل',May:'مايو',Jun:'يونيو',Jul:'يوليو',Aug:'أغسطس',Sep:'سبتمبر',Oct:'أكتوبر',Nov:'نوفمبر',Dec:'ديسمبر'};
 const DAY={Sun:'الأحد',Mon:'الاثنين',Tue:'الثلاثاء',Wed:'الأربعاء',Thu:'الخميس',Fri:'الجمعة',Sat:'السبت'};
 const P=[ /* sentences with a number, an id, or a name inside; the inside part is kept as it is */
  [/^(Sun|Mon|Tue|Wed|Thu|Fri|Sat) (\d+) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(\s+)(\d\d:\d\d)$/,m=>DAY[m[1]]+' '+m[2]+' '+MON[m[3]]+m[4]+m[5]],
  [/^(.+) asks to post in (.+)$/,m=>'يطلب '+m[1]+' النشر في '+m[2]],
  [/^Make the private group (.+) in Buzz with (\d+) members$/,m=>'إنشاء المجموعة الخاصة '+m[1]+' في Buzz بعدد أعضاء '+m[2]],
  [/^Set up the group (.+) in Buzz with (\d+) members$/,m=>'إعداد المجموعة '+m[1]+' في Buzz بعدد أعضاء '+m[2]],
  [/^Send to (.+):$/,m=>'إرسال إلى '+m[1]+':'],
  [/^(\d+) new message\(s\) in (.+)$/,m=>'رسائل جديدة: '+m[1]+' في '+m[2]],
  [/^approved digest (\w+), matching message\(s\) (\d+)$/,m=>'البصمة المعتمدة '+m[1]+'، الرسائل المطابقة '+m[2]],
  [/^(\S+) is close to its budget\.$/,m=>m[1]+' تقترب من حد ميزانيتها.'],
  [/^Budget at (\d+) percent$/,m=>'بلغت الميزانية '+m[1]+' بالمئة'],
  [/^\$([\d.,]+) of \$([\d.,]+) today$/,m=>'$'+m[1]+' من $'+m[2]+' اليوم'],
  [/^(approve|deny) refused: ([\s\S]+)$/,m=>(m[1]==='approve'?'رُفضت الموافقة: ':'رُفض الرفض: ')+(m[2]==='this person may not approve it'?'لا يحق لهذا الشخص أن يوافق':m[2]==='this person may not decide it'?'لا يحق لهذا الشخص أن يبت':m[2])],
  [/^(\d+) needs? you$/,m=>'بانتظارك: '+m[1]],
  [/^AURORA answered (\S+)$/,m=>'أجاب AURORA على '+m[1]]
 ];
 /* more windows, their own file (arabic_work.js): an entry above wins over one there */
 const WK=window.AURORA_AR_WORK;
 if(WK){ for(const k in WK.D) if(!Object.prototype.hasOwnProperty.call(D,k)) D[k]=WK.D[k]; P.push(...WK.P(s=>look(s))); }
 const KEY='aurora.lang', ATTRS=['placeholder','aria-label','title','data-tip'];
 const SKIP='[data-user],script,style,textarea,[contenteditable="true"],[data-langswitch]';
 let lang='en'; try{ lang=localStorage.getItem(KEY)==='ar'?'ar':'en'; }catch(e){}
 const look=s=>{ const t=s.replace(/\s+/g,' ').trim(); if(!t) return null;
  let r=Object.prototype.hasOwnProperty.call(D,t)?D[t]:null;
  if(r==null) for(const [re,fn] of P){ const m=s.trim().match(re); if(m){ r=fn(m); break; } }
  return r==null?null:s.replace(s.trim(),()=>r); };
 const BACK=new Map();
 function text(n){ const e=n.parentElement; if(!e||e.closest(SKIP)) return;
  if(WK&&e.classList.contains(WK.typedBox)) return typing(n,e);
  if(lang==='ar'){ if(n.nodeValue===n.__ar) return; let r=look(n.nodeValue); if(r!=null&&r!==n.nodeValue){ BACK.set(r,n.nodeValue); n.__en=n.nodeValue; n.__ar=r; n.nodeValue=r; } }
  else if(n.__ar!==undefined&&n.nodeValue===n.__ar) n.nodeValue=n.__en;
  else if(n.__ar===undefined&&BACK.has(n.nodeValue)) n.nodeValue=BACK.get(n.nodeValue); /* a copy the page made of a translated box */ }
 /* a sealed screen types letter by letter with textContent+=, so the English so far is kept on the box */
 function typing(n,e){ const v=n.nodeValue; if(lang!=='ar'){ if(e.__ar!==undefined&&v===e.__ar) n.nodeValue=e.__en; return; }
  if(v===e.__ar) return; const en=e.__ar&&v.startsWith(e.__ar)?e.__en+v.slice(e.__ar.length):v, r=look(en)??WK.typedText(en);
  e.__en=en; e.__ar=r==null?en:r; if(e.__ar!==v) n.nodeValue=e.__ar; }
 /* a settings box shows its value, not text: AURORA's own preset values only, put back on English */
 function value(e){ if(e.tagName!=='INPUT'||e.type!=='text'||!WK||!e.closest('.st-main')) return;
  if(lang==='ar'){ const r=WK.values[e.value]; if(r){ e.__v=[e.value,r]; e.value=r; } } else if(e.__v&&e.value===e.__v[1]) e.value=e.__v[0]; }
 function attrs(e){ const sk=e.closest(SKIP); if(sk&&!(sk===e&&e.tagName==='TEXTAREA'&&!e.closest('[data-user]'))) return; /* a textarea's placeholder is AURORA's */
  value(e); for(const a of ATTRS){ const v=e.getAttribute(a); if(v==null) continue; const k=(e.__a||(e.__a={}))[a];
   if(lang==='ar'){ if(k&&k[1]===v) continue; const r=look(v); if(r!=null&&r!==v){ e.__a[a]=[v,r]; e.setAttribute(a,r); } }
   else if(k&&k[1]===v) e.setAttribute(a,k[0]); } }
 function walk(root){ if(root.nodeType===3) return text(root); if(root.nodeType!==1) return;
  attrs(root); const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT); let n; while((n=w.nextNode())) n.nodeType===3?text(n):attrs(n); }
 const watch=new MutationObserver(list=>{ for(const m of list){ if(m.type==='childList') m.addedNodes.forEach(walk); else if(m.type==='characterData') text(m.target); else attrs(m.target); } });
 function apply(){ const h=document.documentElement; h.setAttribute('lang',lang); h.setAttribute('dir',lang==='ar'?'rtl':'ltr');
  watch.disconnect(); walk(h);
  if(lang==='ar') watch.observe(h,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTRS});
  const b=document.querySelector('[data-langswitch]'); if(b){ b.textContent=lang==='ar'?'EN':'ع'; b.lang=lang==='ar'?'en':'ar';
   b.setAttribute('aria-label',lang==='ar'?'Switch to English':'التبديل إلى العربية'); b.title=b.getAttribute('aria-label'); } }
 function set(l){ lang=l==='ar'?'ar':'en'; try{ localStorage.setItem(KEY,lang); }catch(e){} apply(); }
 /* The mockup's own language rows in Settings use the same switch, so two translators never run. */
 window.addEventListener('click',e=>{ const t=e.target.closest&&e.target.closest('[data-sd="lang"],[data-en="lang"]'); if(!t) return;
  const l=t.dataset.v; if(l==='ar'||l==='en'){ e.stopPropagation(); e.preventDefault(); set(l); } else set('en'); },true);
 document.addEventListener('DOMContentLoaded',()=>{ const b=document.createElement('button'); b.type='button'; b.setAttribute('data-langswitch','');
  const bar=document.querySelector('#bar .r'); b.className=bar?'ib':'langfix'; (bar||document.body).appendChild(b);
  b.addEventListener('click',()=>set(lang==='ar'?'en':'ar')); apply(); });
 window.AURORA_LANG={set,get:()=>lang};
})();
