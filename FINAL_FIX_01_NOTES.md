# MOAQIB FINAL FIX 01 — PDF RTL + Transaction Command Center

تاريخ الإصلاح: 2026-08-25

## لماذا صدر هذا الإصلاح؟
بعد اختبار MOAQIB FINAL على Android ظهرت مشكلتان لم تكشفهما اختبارات البنية السابقة:

1. العربية داخل PDF كانت تظهر مفككة/معكوسة في بعض إصدارات Chromium/WebView.
2. تقارير قصيرة كانت تُقسّم إلى صفحات إضافية شبه أو كاملة الفراغ.
3. Transaction Control بقيت بصرياً Bottom Sheet من مرحلة Workspace القديمة رغم أن بقية التطبيق أصبح بلغة التصميم الجديدة.

## إصلاح PDF

### السبب
- مسار html2canvas يعتمد على رسم النص على Canvas، وقد ينتج عنه تشكيل/Bidi عربي غير صحيح على بعض بيئات Android.
- `preparePdfElement()` كان يفرض `min-height:1123px` حتى على التقرير Landscape، ما كان يجبر التقرير القصير على 3 slices تقريباً.
- قالب الإيصال الثابت كان يحتوي أيضاً `min-height` داخلياً غير ضروري.

### الحل المعتمد
- أزيل اعتماد PDF على html2canvas بالكامل.
- أضيف `renderPdfElementNative()`، وهو يمرر DOM عبر SVG `foreignObject` ثم يترك محرك Chromium نفسه يقوم بتشكيل العربية وRTL قبل تحويلها إلى Canvas.
- تم تحويل أي Canvas داخل القالب (مثل QR) إلى PNG قبل تسلسل DOM.
- يبقى الإدراج داخل jsPDF كصورة PNG عالية الجودة.
- أضيف `pdfSliceHasInk()` لمنع إضافة trailing blank slice.
- أزيل فرض A4 min-height من عملية التحضير ومن قالب PDF الثابت.
- تقرير Finance Landscape أصبح يستخدم عرض مصدر 1123px (نسبة A4 Landscape) بدل إجباره على 794px، لتقليل التقسيم غير الضروري لصفحة ثانية.
- `preparePdfElement()` يحافظ الآن على عرض القالب المقصود بدل فرض عرض Portrait على كل التقارير.
- خط PDF يستخدم `Tahoma, Arial, sans-serif` لتجنب اعتماد التشكيل العربي على Web Font خارجي داخل الـSVG.
- Productivity لم تعد تحمّل html2canvas عند أول تصدير؛ jsPDF + QR فقط هما المطلوبان.

## Transaction Command Center
- أزيلت بنية `mq-case-action-*` القديمة بالكامل من Runtime.
- لم تعد النافذة Bottom Sheet.
- أصبحت Command Center مركزية مستقلة، مع:
  - تحديث المسار
  - جدولة متابعة
  - تسجيل دفعة
  - إضافة ملاحظة
  - أولوية المعاملة
  - التلكؤ/إعادة التفعيل
  - تقرير المعاملة
  - حذف المعاملة
- العقود الوظيفية بقيت نفسها (`txActionSheet`, `btn-toggle-stall`, ودوال Core الأصلية).

## قواعد صيانة مهمة
1. لا تعِد html2canvas إلى مسار PDF العربي إلا بعد اختبار Android حقيقي RTL.
2. لا تفرض min-height مساوي A4 على عنصر التقرير؛ حجم A4 يخص صفحة PDF لا DOM المصدر.
3. لا تغير IDs الخاصة بإجراءات المعاملة دون تحديث Core واختبارات Workspace.
4. أي تعديل PDF يجب أن يختبر: تقرير قصير + تقرير طويل + عربية فعلية + صفحة مطبوعة/Rendered.

## Cache
Service Worker: `moaqib-final-fix-01`.
