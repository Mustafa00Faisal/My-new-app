# MOAQIB FINAL — Release Notes

تاريخ الاعتماد: 2026-08-25

## الهدف
هذه الحزمة هي نقطة الإغلاق النهائية لمسار UI/UX Rebuild. لا تضيف ميزة أعمال جديدة ولا تغيّر مخطط البيانات أو قواعد التحاسب. الهدف هو تحويل REBUILD 11 إلى Release Candidate ثابت ومصقول مع معالجة حالات الإقلاع والتعثر الشبكي وتحميل المكتبات الثقيلة.

## ما أضيف في FINAL

### 1) Startup / Boot State
- شاشة تهيئة مستقلة `mq-boot-screen` تظهر من أول لحظة بدل أي شاشة بيضاء أو واجهة نصف محملة.
- تعرض حالة التهيئة/فحص الجلسة/المزامنة.
- تختفي عند الوصول إلى إحدى الحالات الصحيحة فقط: واجهة الدخول، نسخة محلية صالحة، أو بيانات سحابية جاهزة.
- في حال فشل السحابة دون نسخة محلية، يتم إظهار بوابة الدخول برسالة واضحة بدل بقاء التطبيق مخفياً.

### 2) Auth Interaction Hardening
- أزرار الدخول والتسجيل لها `aria-busy` وحالة انتظار مرئية.
- منطق `signInWithPassword`, `signUp` واستدعاء `initializeCloudSync()` بقي كما هو.

### 3) PDF / Chart lazy-loader hardening
- تحميل مكتبات Chart/PDF أصبح محدوداً بمهلة 15 ثانية.
- إذا فشل CDN، تتم إزالة `<script>` الفاشلة من DOM وتُمسح Promise المعلقة، وبالتالي المحاولة التالية تستطيع إعادة التحميل فعلياً.
- لا تغيير في قالب PDF أو حساباته أو جودة PNG/2.5x المعتمدة سابقاً.

### 4) PWA final cache
- إصدار Service Worker النهائي: `moaqib-final-2026-08-25`.
- يستمر Supabase خارج أي Cache للـService Worker.
- App Shell المحلي النهائي مخزن كما هو.

## ما لم يتغير
- Schema / `normalizeDb()`.
- Supabase URL / publishable configuration.
- Auth semantics.
- Cloud snapshot `app_data` و`owner_id`.
- إنشاء/حذف/إنجاز/تلكؤ المعاملات.
- المحطات والملاحظات والمتابعات والدفعات.
- `getPaidAmount()` / `getRemainingAmount()`.
- Finance / Records / Vault / Analytics business calculations.
- Backup / Restore.
- PDF templates and export functions.

## ملفات الصيانة
- `FINAL_AUDIT.md`
- `final_audit_result.json`
- `LEGACY_CLEANUP_LOG.md`
- `FULL_APP_AUDIT_2026-08-25.md`
- جميع Smoke Tests المرحلية محفوظة لتسهيل الصيانة اللاحقة.

## حدود يجب اختبارها على الجهاز الحقيقي قبل نشر إنتاجي واسع
1. Supabase الحقيقي: دخول، إنشاء سجل، إغلاق/فتح، Offline edit، عودة الإنترنت، ثم Sign out/in.
2. PDF حقيقي: تقرير معاملة + إيصال/كشف على هاتف المستخدم؛ بيئة الاختبار لا تعتمد على CDN خارجي end-to-end.
3. الإشعارات الخارجية: تحتاج Backend/VAPID/FCM حسب قناة النشر المستخدمة.

---
## FINAL FIX 01 — Android PDF / Transaction Control
- Fixed broken Arabic shaping/RTL in exported PDF by replacing html2canvas text rasterization with browser-native SVG foreignObject rasterization.
- Removed forced A4 min-height and added trailing blank-page detection.
- Preserved PNG export quality and Olive/Orange PDF identity.
- Rebuilt Transaction Control from the old bottom sheet into the final centered Command Center.
- Regression audit: 86/86 PASS.

---
## FINAL FIX 01 — Android PDF RTL + Transaction Command Center
- Replaced html2canvas PDF rasterization with browser-native HTML/SVG RTL rasterization to fix broken Arabic on Android Chrome/WebView.
- Removed fixed export min-height and added content-aware page trimming to prevent blank trailing pages.
- Rebuilt Transaction Control as a new Case Command Center; old action-sheet presentation removed.
- Core business/data/cloud/accounting logic preserved.
- Acceptance audit: 86/86 PASS.

---

## FINAL FIX 02 — 2026-08-25
- Increased PDF typography slightly without changing the FIX 01 native RTL/pagination engine.
- Corrected Transaction Command Center stall/reactivate control by preserving its new DOM contract instead of replacing it with legacy HTML.
- Service Worker cache bumped to `moaqib-final-fix-02`.
- Audit: 72/72 PASS.
