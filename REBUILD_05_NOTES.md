# MOAQIB UI/UX REBUILD 05 — Transaction Creation Studio

## الهدف
إعادة بناء تجربة تأسيس المعاملة والنماذج السريعة من الصفر مع الحفاظ على Core V6 والعقود البرمجية الحالية.

## ما أُعيد بناؤه
- شاشة تأسيس المعاملة أصبحت `mq-create-*` بالكامل.
- نظام اختيار موحد جديد `mq-picker-*` بدل Bottom Sheet القديم.
- نماذج إضافة العميل/المحامي والشركة أصبحت `mq-form-*`.
- نموذج تحديث مسار المعاملة أصبح يستخدم نفس Form System الجديد.
- بطاقة مراجعة القيد أصبحت Live Dossier ضمن التصميم الجديد.
- الهوية البصرية: Olive Green + Vibrant Orange + Warm Neutrals.

## عقود DOM التي يجب الحفاظ عليها
هذه IDs متصلة مباشرة بـCore ولا يجوز تغييرها دون تعديل واختبار الدوال المقابلة:
- `new-tx-lawyer`
- `new-tx-company`
- `new-tx-type`
- `new-tx-fee`
- `new-tx-preview-*`
- `in-lawyer-name`
- `in-comp-name`
- `in-comp-lawyer`
- `stat-name`
- `stat-user`
- `customSelectModal` / `customSelectList`

## تغييرات app.js المسموح بها في هذه المرحلة
التغيير محصور في ثلاث وظائف فقط:
1. `openCustomSelect()` — أسماء مكونات العرض الجديدة فقط.
2. `updateCustomSelectText()` — استبدال Tailwind state classes بـ`is-placeholder`.
3. `createNewTransaction()` — إعادة مزامنة شكل النموذج بعد نجاح الإنشاء؛ Data mutation نفسها لم تتغير.

## ثوابت لم تتغير
- Supabase / Auth / Cloud Sync.
- Schema / Migration / normalizeDb.
- `saveLawyer()` / `saveCompany()` / `saveStation()`.
- الحسابات `getPaidAmount()` / `getRemainingAmount()`.
- Transaction Workspace mutation paths.
- Backup / Restore / Vault.
- محرك وقالب PDF في هذه المرحلة.

## اختبارات المرحلة
- Creation Flow Smoke.
- Entity Forms Smoke.
- Creation Layout على 360px و412px.
- Transaction Renderer regression.
- Workspace Renderer regression.
- Workspace Layout regression على 360px و412px.
- Static DOM / handler / CSS / JS audit.
- مقارنة `app.js` مع REBUILD 04 المدققة خارج الوظائف الثلاث المسموح تغييرها.

## قاعدة الصيانة
لا تعِد إضافة أي selector يبدأ بـ`v6-newtx-` أو مكونات `v6-select-sheet` / `v6-entity-sheet` / `v6-station-sheet`. النظام الجديد لهذه المساحة هو `mq-create-*` و`mq-picker-*` و`mq-form-*` فقط.
