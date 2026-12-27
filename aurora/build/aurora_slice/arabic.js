/* English and Arabic, one translator, at the display. The server and the Ledger keep English.
   The law: the page shows (a) text a person or an agent wrote, marked data-user and never translated, or
   (b) AURORA's own words, looked up in the closed lists below. A word of AURORA's that is in neither list
   stays in English on screen, where the check counts it. Switching back restores the exact English text.
   One switch: the button in the top bar and on the sign-in page; the choice is kept in this browser. */
(function(){
 const D={
  /* home widgets and the Ask window */
  'No questions yet':'لا أسئلة بعد',
  'Decisions you can make':'قرارات يمكنك البت فيها','Jobs on this desktop':'المهام على سطح المكتب هذا','Jobs done':'المهام المنجزة','Spent on this desktop':'المنفق على سطح المكتب هذا','Signed entries':'القيود الموقّعة',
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
 /* titles, headings, and shared controls of the other windows */
 Object.assign(D,{'978 apps':'978 تطبيقاً','Store':'المتجر','Everything in one place':'كل شيء في مكان واحد','Look and feel':'المظهر','One system, twelve themes, two modes.':'نظام واحد، واثنتا عشرة سمة، ووضعان.','This desktop':'سطح المكتب هذا','Voice, the desktop agent, setup, and the screensaver.':'الصوت، ووكيل سطح المكتب، والإعداد، وشاشة التوقف.','System':'النظام','The Fabline workspace: access, updates, backups, channels, devices, and engines.':'مساحة عمل Fabline: الوصول، والتحديثات، والنسخ الاحتياطية، والقنوات، والأجهزة، والمحركات.','First-run setup':'الإعداد لأول مرة','Step 1 of 15, Welcome.':'الخطوة 1 من 15، الترحيب.','Organization':'المؤسسة','Sign in, directory, integrations, admin, and compliance.':'تسجيل الدخول، والدليل، والتكاملات، والإدارة، والامتثال.','Work you keep repeating':'عمل تكرره باستمرار','Evolve reads the Ledger for patterns in your own work. Say yes and it runs them for you, ready before you ask.':'يقرأ Evolve السجل بحثاً عن أنماط في عملك. وافق فينفذها عنك، جاهزة قبل أن تطلب.','Add anything to your desktop':'أضف أي شيء إلى سطح مكتبك','Any app, agent, use case, or work order can live on your desktop. Pick a size, then drag it where you want it.':'يمكن لأي تطبيق أو وكيل أو حالة استخدام أو أمر عمل أن يعيش على سطح مكتبك. اختر الحجم ثم اسحبه إلى حيث تريد.','Watch':'مشاهدة','A job on screen, in a sealed sandbox':'مهمة على الشاشة داخل بيئة معزولة','Jobs that run on their own. Show AURORA a task once, then choose when it runs and how much it may do without asking.':'مهام تعمل وحدها. أرِ AURORA المهمة مرة واحدة، ثم اختر متى تعمل وما الذي يمكنها فعله دون سؤال.','What it can do':'ما الذي يمكنه فعله','Yield Analyst':'محلل المردود','Finds why yield moved':'يكشف سبب تغير المردود','Learning a new app':'تعلم تطبيق جديد','In a sealed sandbox':'داخل بيئة معزولة','AURORA is learning Yield Analyst':'AURORA يتعلم Yield Analyst','In a sealed sandbox with sample data. Nothing touches your work yet.':'داخل بيئة معزولة ببيانات تجريبية. لا شيء يمس عملك بعد.','Sealed containers in Plant. Each has its own network, disk, CPU, and memory, with VS Code, a terminal, files, git, and agents.':'حاويات معزولة في Plant. لكل منها شبكتها وقرصها ومعالجها وذاكرتها، مع VS Code وطرفية وملفات وgit ووكلاء.','Connect a model':'ربط نموذج','Your own model':'نموذجك الخاص','Connect your own model':'اربط نموذجك الخاص','The seventh engine. A model you run, on your own network or a private endpoint, used like any other engine.':'المحرك السابع. نموذج تشغله أنت على شبكتك أو على نقطة وصول خاصة، ويُستخدم كأي محرك آخر.','Engines and accounts':'المحركات والحسابات','Seven engines':'سبعة محركات','Seven engines. Six sign in with your own subscriptions and keys, and the seventh is your own model. AURORA itself runs in the Fabline workspace.':'سبعة محركات. ستة تدخل باشتراكاتك ومفاتيحك، والسابع نموذجك الخاص. ويعمل AURORA نفسه في مساحة عمل Fabline.','Passwords and Access':'كلمات المرور والوصول','Keys at the gate':'المفاتيح عند البوابة','App logins, model keys, people, and the devices allowed in.':'دخول التطبيقات، ومفاتيح النماذج، والأشخاص، والأجهزة المسموح لها.','Updates':'التحديثات','System and apps':'النظام والتطبيقات','System and app updates arrive as signed packages. If a new version does not come up, AURORA rolls it back.':'تصل تحديثات النظام والتطبيقات حزماً موقعة. وإذا لم تعمل النسخة الجديدة أعادها AURORA.','Backups':'النسخ الاحتياطية','Snapshots and restic':'اللقطات وrestic','ZFS snapshots of the Fabline workspace, with a restic repository copied from a snapshot.':'لقطات ZFS لمساحة عمل Fabline، مع مستودع restic يُنسخ من اللقطة.','Notification channels':'قنوات الإشعارات','Push, Telegram, Slack, Discord, and webhooks':'الدفع وTelegram وSlack وDiscord وwebhooks','Routines and requests report here. An agent can send a report with files to any connected channel.':'ترسل الروتينات والطلبات تقاريرها هنا. يمكن للوكيل إرسال تقرير مع ملفات إلى أي قناة متصلة.','Devices':'الأجهزة','Laptop, tablet, and phone':'الحاسوب والجهاز اللوحي والهاتف','The desktop installs as an app on laptop, tablet, and phone, with push and offline.':'يُثبت سطح المكتب تطبيقاً على الحاسوب والجهاز اللوحي والهاتف، مع الإشعارات والعمل دون اتصال.','Everything people and agents make in Plant. Every version is kept in its project and signed in the Work Ledger.':'كل ما ينتجه الأشخاص والوكلاء في Plant. تُحفظ كل نسخة في مشروعها وتُوقع في سجل العمل.','Identity and directory':'الهوية والدليل','Keycloak in the Fabline workspace':'Keycloak في مساحة عمل Fabline','Overview':'نظرة عامة','Health, seats, pending tasks, and recent admin actions for the Fabline workspace.':'الصحة، والمقاعد، والمهام المعلقة، وآخر أعمال الإدارة في مساحة عمل Fabline.','Integrations':'التكاملات','Teams, Zoom, Webex, and more':'Teams وZoom وWebex والمزيد','Work alongside Teams, Zoom, and Webex. AURORA joins them, it does not replace them.':'اعمل بجانب Teams وZoom وWebex. ينضم إليها AURORA ولا يحل محلها.','Org chart':'الهيكل التنظيمي','From the directory':'من الدليل','Admin console':'وحدة الإدارة','Compliance':'الامتثال','Retention, holds, and discovery':'الاحتفاظ والحجز القانوني والاستكشاف','Rerun of lot 4472':'إعادة فحص الدفعة 4472','Voice':'الصوت','Talk and listen':'تحدث واستمع','Speak to AURORA and hear it answer. Keys stay on the server, never in agents.':'تحدث إلى AURORA واسمعه يجيب. تبقى المفاتيح على الخادم ولا تصل إلى الوكلاء.','Desktop agent':'وكيل سطح المكتب','Freefall or Skyfall on your computer':'Freefall أو Skyfall على حاسوبك','AURORA works on your own computer with Freefall or Skyfall, and checks five things before each risky step.':'يعمل AURORA على حاسوبك عبر Freefall أو Skyfall، ويتحقق من خمسة أمور قبل كل خطوة خطرة.','Setup':'الإعداد','First run, for a company or just you':'التشغيل الأول، لشركة أو لك وحدك','Set up AURORA':'إعداد AURORA','About ten minutes. It starts here in the browser and carries on in the app. Skip any step and come back to it later, or ask AURORA to do it for you.':'نحو عشر دقائق. يبدأ هنا في المتصفح ويستمر في التطبيق. تخطَّ أي خطوة وعد إليها لاحقاً، أو اطلب من AURORA تنفيذها.','Terminal':'الطرفية','MCP servers and skills':'خوادم MCP والمهارات','Tools and know-how for the agents in a project. They reach Claude Code, Codex, Gemini CLI, pi, Antigravity CLI, and Oh My Pi alike. Keys stay in Passwords and Access.':'أدوات وخبرات لوكلاء المشروع. تصل إلى Claude Code وCodex وGemini CLI وpi وAntigravity CLI وOh My Pi على السواء. تبقى المفاتيح في كلمات المرور والوصول.','Search and export':'البحث والتصدير','Air-gapped mode':'وضع العزل عن الشبكة','The Fabline workspace, offline':'مساحة عمل Fabline دون اتصال','Run the whole Fabline workspace with no internet connection.':'شغّل مساحة عمل Fabline كلها دون اتصال بالإنترنت.','App':'التطبيق','The gate':'البوابة','Capabilities':'القدرات','The gate of':'بوابة','The project asks for a capability by name. The core connects its gate to the app that provides it, and drops the variables into the project. The project never holds an address or a key.':'يطلب المشروع القدرة باسمها. تربط النواة بوابته بالتطبيق الذي يوفرها وتضع المتغيرات في المشروع. لا يملك المشروع عنواناً ولا مفتاحاً.','Media':'الوسائط','Finance':'المالية','Open':'فتح','Me':'أنا','Desktops':'أسطح المكتب','Apps':'التطبيقات','Your workspace':'مساحة عملك','History':'السجل الزمني','All':'الكل','This device':'هذا الجهاز','English':'الإنجليزية','Español':'الإسبانية','Off':'متوقف','Default':'افتراضي','Propose':'اقتراح','Act with review':'تنفيذ مع مراجعة','Act and report':'تنفيذ مع إبلاغ','None':'لا شيء','The server':'الخادم','Stable':'مستقر','Daily':'يومياً','Take it over':'تولَّ الأمر','Not now':'ليس الآن','Network':'الشبكة','Mail':'البريد','Orders':'الطلبات','Sheets':'الجداول','Verified':'تم التحقق','Yesterday':'أمس','Start':'ابدأ','Today 08:42':'اليوم 08:42','Active':'نشط','Connected':'متصل','Not connected':'غير متصل','Connect':'اتصال','Disconnect':'قطع الاتصال','Shared':'مشترك','Handover':'تسليم الوردية','Dec 19':'19 ديسمبر','Today 08:31':'اليوم 08:31','Dec 20':'20 ديسمبر','Dec 18':'18 ديسمبر','Web console':'وحدة الويب','Open in browser':'فتح في المتصفح','Groups and roles':'المجموعات والأدوار','Permissions':'الصلاحيات','Policies':'السياسات','Sign-in and directory':'تسجيل الدخول والدليل','Licences and usage':'التراخيص والاستخدام','Audit':'التدقيق','Company':'الشركة','Rename':'تغيير الاسم','Server':'الخادم','Sign-in':'تسجيل الدخول','Directory sync':'مزامنة الدليل','Guests':'الضيوف','Licences used':'التراخيص المستخدمة','Storage':'التخزين','Decline':'رفض الدعوة','Resend':'إعادة الإرسال','Update now':'حدّث الآن','Add 20 hours':'أضف 20 ساعة','Open People':'فتح الأشخاص','Show the audit log':'عرض سجل التدقيق','Messages':'الرسائل','Agent jobs':'مهام الوكلاء','Suspend':'تعليق','Invited':'مدعو','Invite a guest':'دعوة ضيف','Revoke':'إلغاء'});
 Object.assign(D,{'AURORA refused':'رفض AURORA الطلب','The service gave no readable reason.':'لم تذكر الخدمة سبباً مقروءاً.','The service cannot be reached.':'تعذر الوصول إلى الخدمة.','Done':'المنجزة','Dismiss notification':'إغلاق الإشعار'});
 Object.assign(D,{'Open Decide to read the details.':'افتح القرارات لقراءة التفاصيل.'});
 Object.assign(D,{'AURORA is unavailable':'AURORA غير متاح','Your request may not have reached the service. Look in Work when it answers again.':'ربما لم يصل طلبك إلى الخدمة. راجع العمل عندما تستجيب من جديد.','Nothing was sent. Try again when it answers.':'لم يُرسل شيء. حاول مرة أخرى عندما تستجيب.'});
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
 for(const x of window.AURORA_AR||[]){ Object.assign(D,x.D); P.push(...x.P); }   /* other windows' closed lists */
 /* more windows, their own file (arabic_work.js): an entry above wins over one there */
 const WK=window.AURORA_AR_WORK;
 if(WK){ for(const k in WK.D) if(!Object.prototype.hasOwnProperty.call(D,k)) D[k]=WK.D[k]; P.push(...WK.P(s=>look(s))); }
 /* the other windows' words (arabic_windows.js): a word already above wins */
 const MORE=window.AURORA_AR_MORE||{d:{},p:[]}, KEEP=window.AURORA_AR_KEEP||(()=>{});
 for(const k in MORE.d) if(!Object.prototype.hasOwnProperty.call(D,k)) D[k]=MORE.d[k];
 /* a captured part that is itself one of AURORA's words is translated too */
 for(const [rx,ar] of MORE.p) P.push([new RegExp(rx),m=>ar.replace(/\$([1-9])/g,(_,i)=>{ const v=m[+i]||''; return Object.prototype.hasOwnProperty.call(D,v)?D[v]:v; })]);
 /* the chrome: the desktop menu, the teach pill, and two lines with a number or a name in them */
Object.assign(D,{'Desktops':'أسطح المكتب','Each one keeps its own windows, jobs, and decisions.':'يحتفظ كل سطح بنوافذه ومهامه وقراراته.','Here':'هنا','Shared desktop':'سطح مكتب مشترك','Your own notes and tasks':'ملاحظاتك ومهامك الخاصة','New desktop':'سطح مكتب جديد','A fresh desktop for a team or a project':'سطح مكتب جديد لفريق أو مشروع','AURORA is learning':'AURORA يتعلّم'});
P.push([/^in Buzz with (\d+) members?$/,m=>'في Buzz، عدد الأعضاء: '+m[1]],
 [/^Admin center, (.+)$/,m=>'مركز الإدارة، '+(D[m[1]]||m[1])]);
/* the setup wizard's own words */
Object.assign(D,{"Saudi Arabia": "السعودية", "United Arab Emirates": "الإمارات العربية المتحدة", "Qatar": "قطر", "Taiwan": "تايوان", "Japan": "اليابان", "Malaysia": "ماليزيا", "Singapore": "سنغافورة", "France": "فرنسا", "Germany": "ألمانيا", "Somewhere else": "مكان آخر", "Enough for the four local models at once": "يكفي للنماذج المحلية الأربعة معاً", "7.6 TB free on NVMe, mirrored": "7.6 TB متاحة على NVMe، بنسخة مطابقة", "Room for models, files, and 30 days of backups": "متسع للنماذج والملفات ونسخ احتياطية لمدة 30 يوماً", "Well above the 256 GB needed": "أعلى بكثير من 256 GB المطلوبة", "10 Gb link, 0.4 ms to the gateway": "وصلة 10 Gb، و0.4 ms إلى البوابة", "Fast enough for meetings and screen workers": "سريعة بما يكفي للاجتماعات وعمال الشاشة", "All four checks passed.": "نجحت الفحوصات الأربعة.", "QR code to join the tailnet": "رمز QR للانضمام إلى شبكة Tailscale", "as": "باسم", "Joined": "انضم", "Certificate": "الشهادة", "The server answers on port 443 with that certificate": "يجيب الخادم على المنفذ 443 بتلك الشهادة", "Exposure": "الانكشاف", "Nothing answers from the public internet": "لا شيء يجيب من الإنترنت العام", "Personal": "شخصي", "No desktop": "بلا سطح مكتب", "Pairing code for the laptop": "رمز اقتران الحاسوب المحمول", "Pairing code for the phone": "رمز اقتران الهاتف", "Code": "الرمز", ", no passkey yet, two-factor off": "، لا مفتاح مرور بعد، والتحقق بخطوتين متوقف", "All checks passed, Tailscale joined": "نجحت كل الفحوصات، وانضم إلى Tailscale", "waiting on you, first due 08:40": "بانتظارك، أولها مستحق 08:40", "Open WebUI": "Open WebUI"});
P.push([/^Issued for (\S+), valid for 90 days, renews on its own$/,m=>'صادرة لـ '+m[1]+'، صالحة 90 يوماً، وتتجدد تلقائياً'],
 [/^(\S+\.ts\.net) resolves to ([\d.]+)$/,m=>m[1]+' يشير إلى '+m[2]],
 [/^The (.+) workspace, (\S+)$/,m=>'مساحة عمل '+m[1]+'، '+m[2]]);
const KEY='aurora.lang', ATTRS=['placeholder','aria-label','title','data-tip'];
 const SKIP='[data-user],script,style,textarea,[contenteditable="true"],[data-langswitch],[translate="no"]';
 const NOATTR='[data-user],script,style,[data-langswitch],[translate="no"]';   /* a text box's own words are its writer's; its label is AURORA's */
 let lang='en'; try{ lang=localStorage.getItem(KEY)==='ar'?'ar':'en'; }catch(e){}
 /* the mockup writes the company's own name where its sample says Fabline: look the sentence up as Fabline, then put the name back */
 const look=s=>{ const co=window.COMPANY&&window.COMPANY.n; if(!co||co==='Fabline'||s.indexOf(co)<0) return find(s);
  const r=find(s.split(co).join('Fabline')); return r==null?null:r.split('Fabline').join(co); };
 const find=s=>{ const t=s.replace(/\s+/g,' ').trim(); if(!t) return null;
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
 function attrs(e){ if(e.closest(NOATTR)) return;
  value(e); for(const a of ATTRS){ const v=e.getAttribute(a); if(v==null) continue; const k=(e.__a||(e.__a={}))[a];
   if(lang==='ar'){ if(k&&k[1]===v) continue; const r=look(v); if(r!=null&&r!==v){ e.__a[a]=[v,r]; e.setAttribute(a,r); } }
   else if(k&&k[1]===v) e.setAttribute(a,k[0]); } }
 function walk(root){ if(root.nodeType===3) return text(root); if(root.nodeType!==1) return;
  attrs(root); const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT); let n; while((n=w.nextNode())) n.nodeType===3?text(n):attrs(n); }
 const watch=new MutationObserver(list=>{ for(const m of list){ if(m.type==='childList') m.addedNodes.forEach(n=>{ if(n.nodeType===1) KEEP(n); walk(n); }); else if(m.type==='characterData') text(m.target); else attrs(m.target); } });
 function apply(){ const h=document.documentElement; h.setAttribute('lang',lang); h.setAttribute('dir',lang==='ar'?'rtl':'ltr');
  watch.disconnect(); KEEP(h); walk(h);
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
