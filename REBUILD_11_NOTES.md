# MOAQIB — UI/UX REBUILD 11

## Final Legacy Purge + UI Consistency Pass

هذه المرحلة ليست شاشة جديدة؛ هي نقطة تنظيف واعتماد للواجهة كلها بعد إعادة البناء.

### ما تم حذفه فعليًا من Runtime
- `styles.css` القديم بالكامل.
- `tailwind-static.css` بالكامل؛ لم يعد التطبيق يعتمد على Utility CSS قديمة في الواجهة التشغيلية.
- عقود العرض القديمة: `view-section`, `input-field`, `animate-item`, `custom-option`, `translate-y-full`, `app-bg`.
- جسر إعداد Tailwind القديم داخل `app.js`.
- آخر آثار لوحة الألوان البنفسجية القديمة داخل `productivity.css`.

### العقود الجديدة
- `mq-view` بدل `view-section`.
- `mq-field` بدل `input-field`.
- `mq-enter` بدل `animate-item`.
- `is-closed` لحالة النوافذ المتحركة.
- `mq-*` هو namespace الوحيد لطبقة Presentation الأساسية.

### Daily Command Desk
تمت إعادة بناء Daily Workspace بصريًا ضمن هذه المرحلة حتى لا تبقى Bottom Sheet من طبقة الإنتاجية القديمة:
- Desktop/Tablet: Command Desk مركزي مستقل.
- Mobile: Full-screen workspace بارتفاع `100dvh`.
- Olive header + Orange action identity.
- بطاقات اليوم لها `min-height` حتى لا تنهار داخل Grid عند كثرة العناصر.
- قائمة العمل تبقى Scroll مستقلة ومقروءة.

### PWA cleanup
بعد حذف ملفات CSS القديمة:
- تمت إضافة `index.html` و`ui-foundation.css` إلى App Shell في Service Worker.
- Cache version أصبح `moaqib-uiux-rebuild-11`.
- لا توجد أي إشارة في Service Worker إلى `styles.css` أو `tailwind-static.css`.

### Typography consistency
كل `font-size` المعرفة بالـpx في CSS التشغيلي الجديد أصبحت **8.5px أو أكبر**.

### حدود الأمان
لم يتم تغيير Business Logic. المقارنة Function-by-Function مع REBUILD 10 تثبت أن جميع الفروقات داخل `app.js` و`productivity.js` تصبح صفرًا بعد تطبيع أسماء Presentation contracts فقط.

لم تتغير:
- Supabase/Auth/Cloud Sync.
- Schema/Migration.
- إنشاء/حذف/إنجاز/تلكؤ المعاملات.
- الدفعات والمتابعات والملاحظات والمحطات.
- الحسابات المالية.
- Backup/Restore.
- Vault data model.
- PDF template أو PDF functions.

### Maintenance rule بعد REBUILD 11
لا تضف stylesheet توافقية جديدة لإصلاح شاشة قديمة. أي تعديل UI لاحق يجب أن يتم داخل `ui-foundation.css`, `ui-rebuild.css`, أو `productivity.css` بحسب المسؤولية، مع حذف القاعدة المستبدلة بدل تكديس override جديد فوقها.
