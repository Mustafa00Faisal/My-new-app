# MOAQIB — UI/UX REBUILD 10

## نطاق المرحلة
هذه المرحلة تعيد بناء آخر طبقات الـShell العامة التي كانت ما تزال مرتبطة بالواجهة السابقة:

- بوابة تسجيل الدخول / إنشاء الحساب.
- Bottom Navigation.
- مركز التنقل (More Menu).
- البحث الشامل ونتائجه وفلاتره.
- Toasts.
- Alert / Confirm dialogs.
- تنظيف عقود العرض القديمة وأسماء الـCSS الميتة.

## ما تغير بصرياً
- **Access Gate جديد**: بنية جديدة كلياً، Hero زيتوني + بوابة وصول مستقلة، Mobile-first.
- **Primary Dock جديد**: `mq-dock` بدل Bottom Dock السابق، مع Action control مستقل.
- **Navigation Center**: لم يعد Bottom Sheet؛ أصبح Command Palette مستقلاً.
- **Universal Search Desk**: لم يعد Sheet سفلياً؛ على الهاتف أصبح مساحة Full Screen كاملة مع Hero، بحث، فلاتر وResult cards جديدة.
- **System Feedback**: Toasts وAlert/Confirm أعيد تصميمها من الصفر ضمن هوية Olive + Orange.

## تنظيف Legacy المنفذ
تم حذف كل الاعتماد التشغيلي على:

- `v6-auth-*`
- `v6-toast*`
- `v6-system-dialog*`
- `v6-app-dock`
- `v6-dock-create*`
- `v6-nav-badge*`
- `v6-more-*`
- `v6-global-search*`
- `v6-global-result*`
- `v6-system-empty`
- `.bottom-nav`, `.nav-item`, `.modal-overlay`, `.modal-box`
- `v6-shell`, `v6-screen`, `v6-full-redesign`

كما حُذفت جميع `.v6-*` selectors الميتة و`--v6-*` design-token aliases من CSS الحالي بعد إثبات عدم وجود Runtime يعتمد عليها.

تمت إعادة تسمية `ui-redesign.css` إلى **`ui-foundation.css`** لأن الملف لم يعد طبقة Redesign قديمة؛ أصبح فقط foundation primitives تستخدمها الطبقات الحديثة.

## عقود DOM التي تم تنظيف أسمائها
IDs الرئيسية القديمة التي كانت presentation-only تم تحويلها إلى:

- `mq-home-outstanding`
- `mq-home-overdue-count`
- `mq-home-today-count`
- `mq-home-followups`

مع تحديث مراجع `app.js` المقابلة فقط.

## حدود التغيير الوظيفي
لم تتغير وظائف الأعمال التالية:

- Supabase Auth الحقيقي / Cloud Sync.
- Schema / Migration / normalizeDb.
- إنشاء المعاملة والحفظ.
- المدفوع والمتبقي.
- المحطات / المتابعات / الملاحظات / الدفعات.
- Vault / Backup / Restore.
- Finance / Analytics / Records.
- PDF templates ومحرك PDF.
- Productivity Quick Action business routes.

## قاعدة صيانة
أي تطوير لاحق يجب أن يستخدم `mq-*` للمكونات البصرية الجديدة. لا تعِد إضافة `v6-*` selectors أو `--v6-*` UI tokens. كلمة V6 مسموحة فقط عندما تشير إلى Core/Schema/version metadata وليس Presentation contract.
