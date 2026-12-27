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
 /* People, Groups, Agents, Meetings, Inbox, Calendar, Files, Projects, the Activity views, and Search */
 Object.assign(D,{'Workforce':'فريق العمل','Workflows':'سير العمل','Evolve':'التطوير','Cannot be reached':'تعذر الوصول',
  'Members of the Buzz groups you can see on this desktop.':'أعضاء مجموعات Buzz التي تراها على سطح المكتب هذا.','(you)':'(أنت)','In no group yet':'ليس في أي مجموعة بعد',
  'Agents and the Buzz groups they are members of.':'الوكلاء ومجموعات Buzz التي ينتمون إليها.','In no group you can see':'ليس في أي مجموعة تراها',
  'No groups yet.':'لا مجموعات بعد.','No messages yet.':'لا رسائل بعد.','Signature verified':'التوقيع سليم','Signature does not verify':'التوقيع غير سليم','Key':'المفتاح','Agent':'وكيل','Person':'شخص','Unknown':'غير معروف',
  'Add':'إضافة','Message':'رسالة','New group':'مجموعة جديدة','A private stream in Buzz. An owner or admin approves it in Decide.':'قناة خاصة في Buzz. يوافق عليها المالك أو المسؤول في القرارات.',
  'Group name':'اسم المجموعة','Yield Analyst joins as an agent.':'ينضم Yield Analyst بصفته وكيلاً.','Create group':'إنشاء المجموعة',
  'Ended':'انتهى','In the room now:':'في الغرفة الآن:','nobody':'لا أحد','joined':'انضم','Ledger entry':'قيد السجل',', Ledger entry':'، قيد السجل',
  'Asked to join, waiting for the agent':'طُلب انضمامه، بانتظار الوكيل','Invite Yield Analyst':'دعوة Yield Analyst','Meeting name':'اسم الاجتماع','Start meeting':'بدء الاجتماع',
  'Sound and video for people are not connected yet. Agents join through LiveKit.':'الصوت والصورة للأشخاص غير موصولين بعد. ينضم الوكلاء عبر LiveKit.','No meetings yet.':'لا اجتماعات بعد.',
  'Refused:':'رُفض:','The service refused.':'رفضت الخدمة.','stand-in':'بديل مؤقت','(stand-in)':'(بديل مؤقت)','live':'مباشر',
  'Nothing here.':'لا شيء هنا.','Needs your decision':'بحاجة إلى قرارك','Question':'سؤال','For your information':'للعلم',
  'Sorted by a fixed rule, not an agent yet.':'الترتيب بقاعدة ثابتة، وليس بوكيل بعد.',
  'Find a time':'ابحث عن وقت','Title':'العنوان','Minutes':'الدقائق','No free time that day.':'لا وقت متاح في ذلك اليوم.','Booked.':'تم الحجز.','You':'أنت','No events.':'لا مواعيد.',
  'invited with no connected calendar, counted as free.':'مدعوون بلا تقويم موصول، عُدّوا متفرغين.',
  'Only the start of this file is shown.':'تُعرض بداية هذا الملف فقط.','Folder':'مجلد','This folder is empty.':'هذا المجلد فارغ.','This file is not text.':'هذا الملف ليس نصياً.',
  'link(s) leading out of the project are hidden.':'روابط تخرج من المشروع، وقد أُخفيت.','New file name':'اسم الملف الجديد','Text':'النص','Save file':'حفظ الملف','Saved.':'تم الحفظ.','Back to the start':'العودة إلى البداية',
  'Sealed containers for projects are not connected yet.':'الحاويات المعزولة للمشاريع غير موصولة بعد.','Open Files':'فتح الملفات',
  'Live worker screens are not connected yet. Running jobs are listed in Work.':'شاشات العمال المباشرة غير موصولة بعد. المهام الجارية مدرجة في العمل.',
  'Scheduled jobs are not connected yet.':'المهام المجدولة غير موصولة بعد.','Improvements are not connected yet.':'التحسينات غير موصولة بعد.',
  'Search is not connected':'البحث غير موصول','Search across messages, files, and jobs is not connected yet. Nothing is searched.':'البحث في الرسائل والملفات والمهام غير موصول بعد. لا يجري أي بحث.',
  'Search everything':'البحث في كل شيء','Close search':'إغلاق البحث','Filter results':'تصفية النتائج','Results':'النتائج',
  'asks to post in':'يطلب النشر في','to the group':'إلى المجموعة','Start the worker:':'بدء العامل:','Send to':'إرسال إلى','Make the private group':'إنشاء المجموعة الخاصة','Set up the group':'إعداد المجموعة',
  'Date':'التاريخ','(agent)':'(وكيل)',
  'meeting':'اجتماع','work calendar':'تقويم العمل','aurora':'AURORA','Busy':'مشغول','Joined meeting':'انضم إلى الاجتماع'
 });
 /* what the services answer when they refuse, and the state of each source */
 const SAID={'read now':'قُرئ الآن','stand-in connected':'البديل المؤقت موصول','not connected':'غير موصول','Buzz did not answer':'لم يُجب Buzz','the connector file cannot be read':'تعذرت قراءة ملف الموصل',
  'the connector file has the wrong shape':'ملف الموصل بصيغة خاطئة','from the Ledger':'من السجل','kept on this server':'محفوظ على هذا الخادم','folders on this server':'مجلدات على هذا الخادم',
  'you are not in that group':'لست في تلك المجموعة','only a person types here':'الكتابة هنا للأشخاص فقط','a message has 1 to 4000 characters':'الرسالة من 1 إلى 4000 حرف',
  'a group name is 1 to 50 letters, digits, spaces, hyphens, or underscores':'اسم المجموعة من 1 إلى 50 من الحروف أو الأرقام أو المسافات أو الشرطات','a group with that name exists':'توجد مجموعة بهذا الاسم',
  'that person or agent is not on record here':'هذا الشخص أو الوكيل غير مسجل هنا','that agent cannot be added':'لا يمكن إضافة هذا الوكيل',
  'a meeting name is 1 to 50 letters, digits, spaces, hyphens, or underscores':'اسم الاجتماع من 1 إلى 50 من الحروف أو الأرقام أو المسافات أو الشرطات','that room is on another desktop':'تلك الغرفة على سطح مكتب آخر','that meeting is not running':'ذلك الاجتماع غير جارٍ',
  'a meeting has a title':'للاجتماع عنوان','a meeting ends after it starts':'ينتهي الاجتماع بعد بدئه','15 to 480 minutes inside one day':'من 15 إلى 480 دقيقة في يوم واحد','someone is busy then; nothing was booked':'أحدهم مشغول حينها، ولم يُحجز شيء',
  'a work calendar cannot be read, so no time can be called free':'تعذرت قراءة أحد تقاويم العمل، فلا يمكن اعتبار أي وقت متاحاً','no such project':'لا يوجد مشروع بهذا الاسم','a file here is text of at most 64 KiB':'الملف هنا نص لا يتجاوز 64 كيلوبايت'};
 Object.assign(D,SAID);
 const SOURCE={'Decide':'القرارات','Buzz':'Buzz','Mail connector':'موصل البريد','Chat connector':'موصل المحادثة','Meetings':'الاجتماعات','Bookings':'الحجوزات','Work calendar connector':'موصل تقويم العمل','AgentVerse project homes':'مجلدات مشاريع AgentVerse'};
 const when=t=>t.replace(/(\d+) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec),? (?:at )?(\d\d:\d\d)/g,(a,d,m,h)=>d+' '+MON[m.slice(0,3)]+'، '+h).replace(/ to /,' إلى ');
 P.push(
  [/^(Decide|Buzz|Mail connector|Chat connector|Meetings|Bookings|Work calendar connector|AgentVerse project homes): (live|stand-in), (.+)$/,m=>SOURCE[m[1]]+': '+(m[2]==='live'?'مباشر':'بديل مؤقت')+'، '+(SAID[m[3]]||m[3].replace(/^(\d+) file\(s\) cannot be read$/,'ملفات تتعذر قراءتها: $1'))],
  [/^(\d+) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec),? (?:at )?\d\d:\d\d( to .+)?$/,m=>when(m[0])],
  [/^(\d\d:\d\d) UTC$/,m=>m[1]+' بالتوقيت العالمي'],
  [/^(\d+) B$/,m=>m[1]+' بايت'],
  [/^(Private|Open) (stream|forum|dm) in Buzz$/,m=>({stream:'قناة',forum:'منتدى',dm:'رسائل مباشرة'})[m[2]]+' '+(m[1]==='Private'?'خاصة':'مفتوحة')+' في Buzz'],
  [/^Message (.+), or @Yield Analyst to ask$/,m=>'اكتب رسالة إلى '+m[1]+'، أو اسأل @Yield Analyst'],
  [/^Refused: ([\s\S]+)$/,m=>'رُفض: '+(SAID[m[1]]||m[1])],
  [/^Waits in Decide as (\S+)$/,m=>'ينتظر في القرارات برقم '+m[1]],
  [/^Sent to (.+)$/,m=>'أُرسل إلى '+m[1]],
  [/^(.+) is not in the group (.+)$/,m=>m[1]+' ليس في المجموعة '+m[2]],
  [/^Add (.+) to the group (.+)$/,m=>'إضافة '+m[1]+' إلى المجموعة '+m[2]]
 );
 const KEY='aurora.lang', ATTRS=['placeholder','aria-label','title','data-tip'];
 const SKIP='[data-user],script,style,textarea,[contenteditable="true"],[data-langswitch]', NOATTR='[data-user],script,style,[data-langswitch]';   // a text box's own words are its writer's; its label is AURORA's
 let lang='en'; try{ lang=localStorage.getItem(KEY)==='ar'?'ar':'en'; }catch(e){}
 const look=s=>{ const t=s.replace(/\s+/g,' ').trim(); if(!t) return null;
  let r=Object.prototype.hasOwnProperty.call(D,t)?D[t]:null;
  if(r==null) for(const [re,fn] of P){ const m=s.trim().match(re); if(m){ r=fn(m); break; } }
  return r==null?null:s.replace(s.trim(),()=>r); };
 function text(n){ const e=n.parentElement; if(!e||e.closest(SKIP)) return;
  if(lang==='ar'){ if(n.nodeValue===n.__ar) return; const r=look(n.nodeValue); if(r!=null&&r!==n.nodeValue){ n.__en=n.nodeValue; n.__ar=r; n.nodeValue=r; } }
  else if(n.__ar!==undefined&&n.nodeValue===n.__ar) n.nodeValue=n.__en; }
 function attrs(e){ if(e.closest(NOATTR)) return; for(const a of ATTRS){ const v=e.getAttribute(a); if(v==null) continue; const k=(e.__a||(e.__a={}))[a];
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
