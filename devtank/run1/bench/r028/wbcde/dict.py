A = "tree/aurora_slice/arabic.js"
s = open(A, encoding="utf-8").read()
new = r""" /* People, Groups, Agents, Meetings, Inbox, Calendar, Files, Projects, the Activity views, and Search */
 Object.assign(D,{'Workforce':'فريق العمل','Workflows':'سير العمل','Evolve':'التطوير','Cannot be reached':'تعذر الوصول',
  'Members of the Buzz groups you can see on this desktop.':'أعضاء مجموعات Buzz التي تراها على سطح المكتب هذا.','(you)':'(أنت)','In no group yet':'ليس في أي مجموعة بعد',
  'Agents and the Buzz groups they are members of.':'الوكلاء ومجموعات Buzz التي ينتمون إليها.','In no group you can see':'ليس في أي مجموعة تراها',
  'No groups yet.':'لا مجموعات بعد.','No messages yet.':'لا رسائل بعد.','Signature verified':'التوقيع سليم','Signature does not verify':'التوقيع غير سليم','Key':'المفتاح','Agent':'وكيل','Person':'شخص','Unknown':'غير معروف',
  'Add':'إضافة','Message':'رسالة','New group':'مجموعة جديدة','A private stream in Buzz. An owner or admin approves it in Decide.':'قناة خاصة في Buzz. يوافق عليها المالك أو المسؤول في القرارات.',
  'Group name':'اسم المجموعة','Yield Analyst joins as an agent.':'ينضم Yield Analyst بصفته وكيلاً.','Create group':'إنشاء المجموعة',
  'Running':'قيد التنفيذ','Ended':'انتهى','In the room now:':'في الغرفة الآن:','nobody':'لا أحد','joined':'انضم','Ledger entry':'قيد السجل',', Ledger entry':'، قيد السجل',
  'Asked to join, waiting for the agent':'طُلب انضمامه، بانتظار الوكيل','Invite Yield Analyst':'دعوة Yield Analyst','Meeting name':'اسم الاجتماع','Start meeting':'بدء الاجتماع',
  'Sound and video for people are not connected yet. Agents join through LiveKit.':'الصوت والصورة للأشخاص غير موصولين بعد. ينضم الوكلاء عبر LiveKit.','No meetings yet.':'لا اجتماعات بعد.',
  'Refused:':'رُفض:','The service refused.':'رفضت الخدمة.','stand-in':'بديل مؤقت','(stand-in)':'(بديل مؤقت)','live':'مباشر',
  'Open Decide':'فتح القرارات','Nothing here.':'لا شيء هنا.','Needs your decision':'بحاجة إلى قرارك','Question':'سؤال','For your information':'للعلم',
  'Sorted by a fixed rule, not an agent yet.':'الترتيب بقاعدة ثابتة، وليس بوكيل بعد.',
  'Find a time':'ابحث عن وقت','Title':'العنوان','Day':'النهار','Minutes':'الدقائق','No free time that day.':'لا وقت متاح في ذلك اليوم.','Booked.':'تم الحجز.','You':'أنت','No events.':'لا مواعيد.',
  'invited with no connected calendar, counted as free.':'مدعوون بلا تقويم موصول، عُدّوا متفرغين.',
  'Only the start of this file is shown.':'تُعرض بداية هذا الملف فقط.','Folder':'مجلد','This folder is empty.':'هذا المجلد فارغ.','This file is not text.':'هذا الملف ليس نصياً.',
  'link(s) leading out of the project are hidden.':'روابط تخرج من المشروع، وقد أُخفيت.','New file name':'اسم الملف الجديد','Text':'النص','Save file':'حفظ الملف','Saved.':'تم الحفظ.','Back to the start':'العودة إلى البداية',
  'Sealed containers for projects are not connected yet.':'الحاويات المعزولة للمشاريع غير موصولة بعد.','Open Files':'فتح الملفات',
  'Live worker screens are not connected yet. Running jobs are listed in Work.':'شاشات العمال المباشرة غير موصولة بعد. المهام الجارية مدرجة في العمل.',
  'Scheduled jobs are not connected yet.':'المهام المجدولة غير موصولة بعد.','Improvements are not connected yet.':'التحسينات غير موصولة بعد.',
  'Search is not connected':'البحث غير موصول','Search across messages, files, and jobs is not connected yet. Nothing is searched.':'البحث في الرسائل والملفات والمهام غير موصول بعد. لا يجري أي بحث.',
  'Search everything':'البحث في كل شيء','Close search':'إغلاق البحث','Filter results':'تصفية النتائج','Results':'النتائج',
  'asks to post in':'يطلب النشر في','to the group':'إلى المجموعة','Start the worker:':'بدء العامل:','Send to':'إرسال إلى','Make the private group':'إنشاء المجموعة الخاصة','Set up the group':'إعداد المجموعة',
  'Teach a task':'علّم مهمة','Done':'المنجزة'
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
"""
assert s.count(" const P=[ /*") == 1
s = s.replace(" const KEY='aurora.lang'", """ P.push(
  [/^(Decide|Buzz|Mail connector|Chat connector|Meetings|Bookings|Work calendar connector|AgentVerse project homes): (live|stand-in), (.+)$/,m=>SOURCE[m[1]]+': '+(m[2]==='live'?'مباشر':'بديل مؤقت')+'، '+(SAID[m[3]]||m[3].replace(/^(\\d+) file\\(s\\) cannot be read$/,'ملفات تتعذر قراءتها: $1'))],
  [/^(\\d+) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec),? (?:at )?\\d\\d:\\d\\d( to .+)?$/,m=>when(m[0])],
  [/^(\\d\\d:\\d\\d) UTC$/,m=>m[1]+' بالتوقيت العالمي'],
  [/^(\\d+) B$/,m=>m[1]+' بايت'],
  [/^(Private|Open) (stream|forum|dm) in Buzz$/,m=>({stream:'قناة',forum:'منتدى',dm:'رسائل مباشرة'})[m[2]]+' '+(m[1]==='Private'?'خاصة':'مفتوحة')+' في Buzz'],
  [/^Message (.+), or @Yield Analyst to ask$/,m=>'اكتب رسالة إلى '+m[1]+'، أو اسأل @Yield Analyst'],
  [/^Refused: ([\\s\\S]+)$/,m=>'رُفض: '+(SAID[m[1]]||m[1])],
  [/^Waits in Decide as (\\S+)$/,m=>'ينتظر في القرارات برقم '+m[1]],
  [/^Sent to (.+)$/,m=>'أُرسل إلى '+m[1]],
  [/^(.+) is not in the group (.+)$/,m=>m[1]+' ليس في المجموعة '+m[2]],
  [/^Add (.+) to the group (.+)$/,m=>'إضافة '+m[1]+' إلى المجموعة '+m[2]]
 );
""" + " const KEY='aurora.lang'")
s = s.replace(" const KEY='aurora.lang'", new + " const KEY='aurora.lang'", 1) if False else s.replace(" P.push(\n", new + " P.push(\n", 1)
open(A, "w", encoding="utf-8").write(s)
