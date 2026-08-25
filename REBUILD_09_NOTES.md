# MOAQIB UI/UX REBUILD 09 — Control OS + Action Launchpad

## الهدف
إعادة بناء مركز التحكم والإعدادات ودليل العلاقات من الصفر، وإعادة Quick Actions مرة ثانية بشكل جذري بعد ملاحظة المستخدم أن بنية الـBottom Sheet السابقة ما زالت قريبة من القديم.

## ما أُعيد بناؤه
- **Quick Actions** لم تعد Bottom Sheet؛ أصبحت **Command Launchpad** مركزية مستقلة.
- إنشاء معاملة جديدة أصبح الإجراء الرئيسي داخل Launchpad، وبقية الإجراءات أصبحت Matrix 2×2.
- شاشة اختيار المعاملة للإجراء السريع أصبحت Command Picker مستقلة بنفس اللغة البصرية.
- **Control Center** أصبح **Control OS** جديدًا بأربع مساحات: الهوية / العلاقات / البيانات / النظام.
- هوية المكتب والتوقيع الإلكتروني أعيد تقديمهما عبر Identity Studio جديد.
- دليل المحامين والشركات أعيد بناؤه بمكونات Directory جديدة، بما في ذلك الـRenderer الديناميكي.
- Backup/Restore وSnapshot أعيد تنظيمهما داخل Data Console.
- Sync / Notifications / Health / Danger Zone أعيد تنظيمها داخل System Console.
- Renderer فحص صحة البيانات أعيد تصميمه دون تغيير قواعد الفحص نفسها.

## عقود Core التي لم تتغير
- Supabase / Auth / Cloud Sync.
- DB Schema / normalizeDb / Migration.
- حسابات الأتعاب والمدفوع والمتبقي.
- إنشاء المعاملة ومسارات التعديل والحذف والإنجاز والتلكؤ.
- Workspace / Finance / Records / Vault / Analytics.
- Backup/Restore business logic.
- PDF templates / PDF engine.
- `beginQuickAction()` و `chooseQuickTransaction()` يحافظان على نفس routing والمنطق.

## تغييرات JavaScript المقصودة فقط
### app.js
- `renderSettingsEntities()` — Presentation markup فقط.
- `runDatabaseHealthCheck()` — Presentation markup/class names فقط؛ قواعد الفحص نفسها محفوظة.

### productivity.js
- `renderQuickPicker()` — Presentation markup فقط.

## ملاحظة تدقيق مهمة
أثناء الاستبدال الأول لكتلة الإعدادات التقط الفحص البنيوي أن Bottom Navigation كانت ملاصقة للكتلة المستبدلة وتم حذفها ضمن النطاق بالخطأ. تم **إرجاعها قبل الاعتماد** وإعادة فحص جميع IDs وDOM references والـhandlers. النسخة النهائية لا تحتوي هذا الخلل. هذه الحادثة سبب إضافي لعدم اعتماد أي مرحلة بدون Audit.

## ما بقي من Legacy ولم يُحذف عمدًا بعد
لا تزال بعض العائلات القديمة مستخدمة فعليًا في أجزاء لم تصلها إعادة البناء النهائية، أهمها:
- `v6-app-dock` — الـBottom Dock الحالي.
- `v6-more-*` — More menu.
- `v6-global-*` — Global Search.
- `v6-auth-*` — Login/Auth gate.
- `v6-system-dialog-*` / `v6-toast-*` — الحوارات والتنبيهات النظامية.

هذه ليست مخلفات ميتة؛ ستزال عندما يعاد بناء هذه الأجزاء في المرحلة التالية، ولا يجوز حذفها قبل ذلك.

## قاعدة الصيانة
أي حذف Legacy لاحق يجب أن يسبقه بحث Runtime ثم فحص IDs/handlers ثم Regression. لا يُحذف Selector لمجرد أن اسمه قديم إذا كان جزء مستخدم ما زال يعتمد عليه.
