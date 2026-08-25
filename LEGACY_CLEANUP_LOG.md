# MOAQIB — Legacy Cleanup Log

This file is cumulative. It exists so maintenance can distinguish intentional deletions from missing code.

## REBUILD 02
### Removed
- Old Dashboard DOM between Home and New Transaction sections.
- Dashboard-only CSS from `ui-redesign.css`.
- Home-only Productivity CSS from `productivity.css`.
- Old Home overrides from `ui-rebuild.css`.

### Intentionally retained
- `ui-redesign.css` itself because other screens still depend on its classes. It will be reduced screen-by-screen only after each replacement passes audit.
- Core `renderAll()`, `renderV6Dashboard()` calculations, Daily Queue ranking logic and all Supabase/business functions.

### Why
The project is being rebuilt screen-by-screen without stacking dead CSS. Each completed screen becomes owned by `ui-rebuild.css`, while its proven-dead legacy presentation rules are removed from older layers.

## REBUILD 03
### Removed
- Entire legacy Transaction Center DOM and its duplicated hidden stalled view.
- All legacy `v6-hub-*` and old transaction-card presentation rules.
- Shared `v6-empty-state` was NOT deleted because Archive/Finance still depend on it; its removal is deferred to those rebuild stages.
- Old stalled-list rendering/search compatibility code that no longer had a visible UI.
- Dead transaction-card performance containment selector.

### Replaced by
- One `mq-cases-*` Case Command Center.
- One `mq-case-*` transaction card system.

### Safety evidence
The old `switchTab('stalled')` route already redirected to `view-active`; repository-wide reference checks confirmed the hidden `view-stalled` DOM was no longer required. Core transaction mutations, Supabase, migration, accounting, PDF and workspace operations were not removed.



## REBUILD 04 — Transaction Workspace
- Removed legacy Transaction Details visual block from `ui-redesign.css`.
- Removed FULL REDESIGN 02 Workspace/route/finance/history/action-sheet CSS block.
- Removed old Transaction Workspace DOM classes and hidden panel/tab structure from `index.html`.
- Removed old renderer markup that emitted Tailwind cards for notes, follow-ups, payments and timeline.
- Removed legacy `v6-*` transaction composer IDs; replaced with `tx-*` contracts.
- Retained Core transaction mutation functions and audited financial helpers unchanged in behavior.

---

## UI/UX REBUILD 05 — Transaction Creation + Forms

### أزيل فعليًا من Runtime
- DOM القديم لشاشة تأسيس المعاملة المبني على `v6-newtx-*`.
- CSS الخاص بـ`v6-newtx-*`, `v6-review-*`, `v6-dept-*`, `v6-money-input`.
- Bottom Sheet القديم لإضافة المحامي/الشركة: `v6-entity-sheet` / `v6-entity-modal` / `v6-sheet-submit` / `v6-sheet-select`.
- Custom Select القديم: `v6-select-sheet` / `v6-select-option` / `v6-select-title-icon`.
- Route Update Sheet القديم: `v6-station-sheet` / `v6-station-icon` / `v6-station-field` / `v6-station-actions`.
- Tailwind text-state classes داخل `updateCustomSelectText()` واستبدالها بحالة `is-placeholder` المحلية.

### البديل الجديد
- `mq-create-*` — Transaction Creation Studio.
- `mq-picker-*` — Unified Picker.
- `mq-form-*` — Quick Form System.

### ما لم يُحذف ولماذا
- `v6-entity-*` الخاصة **بدليل الكيانات داخل الإعدادات** ما زالت مستخدمة في Control Center وليست من نماذج الإضافة القديمة. ستزال عندما يعاد بناء شاشة الإعدادات/الكيانات لاحقًا.
- `v6-global-search-*` ما زالت مستخدمة في البحث الشامل وستعاد بناؤها في مرحلتها.
- `v6-system-dialog-*` ما زالت طبقة Confirm/Alert النشطة، وستنتقل إلى النظام الجديد في مرحلة System UI لاحقة.

### حدود التغيير البرمجي
`app.js` تغيّر فقط في `openCustomSelect()`, `updateCustomSelectText()`, وUI reset داخل `createNewTransaction()`. جميع وظائف Core الأخرى بقيت مطابقة للنسخة المدققة السابقة.


## REBUILD 06 — Finance Desk
- Removed the legacy Finance Desk HTML and replaced it with `mq-finance-*` / `mq-ledger-*`.
- Removed legacy finance/accounting/ledger CSS from `ui-redesign.css`.
- Removed old ledger classes from dynamic `renderAccounting()` output.
- Removed finance dependency on the shared `v6-empty-state`; Archive remains the only current runtime owner of that legacy empty-state family until its rebuild.
- Kept V6 financial data scopes unchanged and documented the ledger-vs-portfolio scope distinction.

- Missing PWA icon assets discovered by REBUILD 06 audit were restored at the paths already referenced by the manifest/service worker (`icons/icon-192.png`, `icons/icon-512.png`).

## REBUILD 07 — Records / Vault / Quick Command
### Removed from runtime
- Legacy Records Center presentation: `v6-records-*`, `v6-record-*`, and the shared `v6-empty-state` family.
- Legacy Vault presentation: `v6-vault-*`.
- Legacy archive card family: `v6-archive-card`, `v6-archive-check`, `v6-archive-copy`, `v6-archive-date`.
- Legacy vault Lightbox presentation: `v6-lightbox-*` and Tailwind `scale-95/scale-100/opacity-100` state toggles for document preview.
- Previous Quick Actions layout: `mq-quick-grid`, `mq-quick-sheet` and its old card styling.
- Previous Quick transaction-picker rows: `mq-picker-item`, `mq-picker-state`, `mq-picker-copy` in the Productivity layer.

### Replaced by
- `mq-records-*` — Records Command Center shell and mode switch.
- `mq-archive-*` — completed-case ledger.
- `mq-vault-*` — company vault console, document library and secure preview.
- `mq-quick-command-*` — global Quick Command deck.
- `mq-action-picker-*` — Quick Action transaction picker.

### Safety boundary
- Archive definition remains `status === 'completed'`.
- Vault files remain Base64 documents and keep the existing compression/upload/delete functions.
- `beginQuickAction()` and `chooseQuickTransaction()` are byte-for-byte unchanged from REBUILD 06.
- No Supabase/Auth/Sync, accounting, transaction mutation or PDF business rule was changed.

## REBUILD 08 — Analytics Command Center
### Removed from runtime
- Legacy Analytics shell and cards: `v6-insights-*`, `v6-insight-*`, `v6-ranking-*`, `v6-screen-insights`.
- Old purple Chart.js presentation (`#4f46e5`, `#9333ea`) from the Analytics renderer.
- Old dynamic top-company ranking markup that emitted `v6-ranking-*` rows.
- Analytics-only media-query remnants from `ui-redesign.css`.

### Replaced by
- `mq-analytics-*` — a dedicated Analytics Command Center.
- Completion ring, collection-health bar, workload pulse and executive KPI system.
- Olive/Orange Chart.js palette while preserving the existing chart canvas IDs and data sources.
- `mq-analytics-rank-*` for the top-company portfolio ranking.

### Safety boundary
- `renderAnalyticsData()` is the only named `app.js` function changed from REBUILD 07.
- `getPaidAmount()` / `getRemainingAmount()` remain the sole financial helpers used by analytics totals.
- Supabase/Auth/Sync, transaction mutations, Finance, Records/Vault, Workspace, PDF and Productivity logic remain unchanged.
- The Stage 07 Records layout smoke marker was updated because the old Analytics HTML comment was intentionally deleted; this was a test-maintenance change, not an application regression.

---

## REBUILD 09 — Control OS + Action Launchpad

### أزيل من Runtime بعد الاستبدال
- `v6-control-*`
- `v6-entity-*`
- `v6-settings-panel`
- `v6-health-*` presentation layer
- `v6-backup-*` presentation layer
- `v6-danger-*` presentation layer الخاصة بمركز التحكم القديم
- Quick Actions السابقة من REBUILD 07/08: `mq-quick-command*`, `mq-action-picker*`, `mq-quick-feature*`, `mq-quick-tile*`

### استُبدل بـ
- `mq-control-*`, `mq-identity-*`, `mq-directory-*`, `mq-data-*`, `mq-system-*`, `mq-health-*`, `mq-danger-*`
- `mq-launch-*` للـQuick Launchpad والـTransaction Picker.

### تنظيف JavaScript الديناميكي
- `renderSettingsEntities()` لم يعد يولد entity cards القديمة.
- `runDatabaseHealthCheck()` لم يعد يولد health/backup presentation القديمة.
- `renderQuickPicker()` لم يعد يولد Action Picker القديم.

### مؤجل عمدًا لأنه ما زال مستخدمًا
- `v6-app-dock`
- `v6-more-*`
- `v6-global-*`
- `v6-auth-*`
- `v6-system-dialog-*`
- `v6-toast-*`

سيتم التعامل معها ضمن إعادة بناء App Shell المتبقي / Search / More / Auth / System Feedback. حذفها الآن سيكسر أجزاء نشطة من التطبيق.

---

## UI/UX REBUILD 10 — Global Shell Purge

تم استبدال Auth Gate، Primary Navigation، More Menu، Global Search، Toasts وSystem Dialogs بمكونات `mq-*` جديدة كلياً.

### حُذف من Runtime/CSS
- `v6-auth-*`
- `v6-toast*`
- `v6-system-dialog*`
- `v6-app-dock`, `v6-dock-create*`, `v6-nav-badge*`
- `v6-more-*`
- `v6-global-search*`, `v6-global-result*`, `v6-system-empty`
- `.bottom-nav`, `.nav-item`, `.modal-overlay`, `.modal-box`
- `v6-shell`, `v6-screen`, `v6-full-redesign`
- كل `.v6-*` selectors التي أصبحت Dead CSS.
- كل `--v6-*` presentation aliases؛ `mq-*` أصبح design-token namespace الوحيد.

### إعادة تسمية ملف
`ui-redesign.css` → `ui-foundation.css` بعد إزالة بقايا الـRedesign القديمة.

### ملاحظة أمان
V6 بقيت كاسم Core/Schema/version عند الحاجة. لم يتم تغيير منطق قاعدة البيانات أو الحسابات أو المزامنة أو PDF أثناء عملية التنظيف.

---

## UI/UX REBUILD 11 — Final Legacy Purge

### Removed physically
- `styles.css` — legacy V6 presentation bundle removed from runtime/package.
- `tailwind-static.css` — no longer required after remaining utility classes were replaced by explicit `mq-*` contracts.
- Tailwind compatibility config bridge from `app.js`.

### Presentation contract migration
- `view-section` → `mq-view`
- `input-field` → `mq-field`
- `animate-item` → `mq-enter`
- `translate-y-full` → `is-closed`
- `custom-option` removed; `mq-picker-option` is canonical.
- `app-bg` and remaining Tailwind utility classes removed from static HTML.

### Last visual leftovers removed
- Old purple RGBA accents in Productivity UI.
- Visible V6 branding strings used only as UI copy were replaced with neutral MOAQIB Core wording; internal schema/version logic was not renamed.
- Daily Workspace was rebuilt as Daily Command Desk rather than retaining the prior bottom-sheet presentation.

### Safety proof
All named functions in `app.js` and `productivity.js` are semantically unchanged versus REBUILD 10 after normalizing presentation-contract renames. Core financial, Supabase, migration, mutation, backup, vault and PDF functions remain directly unchanged.

---

## MOAQIB FINAL — Release Hardening

لا يوجد Legacy UI جديد تمت تغطيته في هذه المرحلة؛ REBUILD 11 كان قد أنهى purge الواجهة القديمة. FINAL أضاف فقط طبقات تشغيل حديثة:
- `mq-boot-*` كحالة إقلاع صريحة بدل أي blank/half-rendered state.
- Busy state للـAuth buttons.
- Lazy CDN loader قابل للإعادة بعد الفشل بدلاً من الاحتفاظ بـscript/Promise معطلة.
- Service Worker cache version نهائي.

لا تغيير في Schema أو Finance أو Transactions أو Vault أو Backup أو PDF templates.

---
## FINAL FIX 01 — 2026-08-25
- Removed remaining transaction action Bottom Sheet presentation: `mq-case-action-*`, `mq-case-priority-control`, `mq-case-secondary-actions`.
- Replaced with centered `mq-tx-command-*` Command Center while preserving action IDs/functions.
- Removed html2canvas as a runtime PDF dependency.
- Removed forced PDF A4 DOM min-heights that generated blank pages.
- Added native browser RTL raster path (`renderPdfElementNative`) and blank-slice guard.

## FINAL FIX 01 — 2026-08-25
- Removed runtime dependency on html2canvas for PDF rasterization after Android Arabic shaping failure.
- Removed forced A4 export min-height that created trailing blank pages.
- Removed old Transaction Control presentation selectors: `mq-case-action-sheet`, `mq-case-action-grid`, `mq-case-secondary-actions`, `mq-case-priority-control`, `mq-case-action-head`.
- Added one replacement UI family only: `mq-tx-command-*`.
- Preserved all transaction mutation contracts and IDs.

### FINAL FIX 02 — stall control runtime cleanup
- Removed the last legacy `innerHTML` replacement for `btn-toggle-stall` inside `openTxDetails()`.
- The new Case Command Center component now remains structurally stable at runtime; only its state text/icon/class changes.
