# MOAQIB FINAL FIX 02 — Maintenance Notes

Date: 2026-08-25

## Scope
This hotfix intentionally changes only two visible issues reported after FINAL FIX 01.

### 1) Transaction stall / reactivate control
- Root cause: `openTxDetails()` replaced the entire new `btn-toggle-stall` component with legacy two-node HTML via `innerHTML`. The replacement no longer matched the Command Center grid contract, which allowed the status text to become oversized and overlap the lower controls.
- Fix: keep the Command Center button DOM stable and update only:
  - `btn-toggle-stall-title`
  - `btn-toggle-stall-subtitle`
  - the icon inside `btn-toggle-stall-icon`
  - `is-stall` / `is-reactivate` state class.
- Visible copy is intentionally shorter:
  - Active case: `إيقاف مؤقت` + `نقل المعاملة إلى حالة التلكؤ`.
  - Stalled case: `تفعيل المعاملة` + `إلغاء التلكؤ والعودة للعمل`.
- Typography is explicitly bounded to 9.5px / 8.5px so it cannot inherit an oversized global style.

### 2) PDF typography
The native RTL PDF rendering and pagination engine from FIX 01 is unchanged.
Only typography was increased modestly for readability:
- Finance landscape table: 10px -> 11.5px.
- Finance title: 24px -> 26px; summary values: 16px -> 18px.
- Transaction report detail table: 11px -> 12px; section tables are larger as well.
- Receipt/account template title and core identity fields increased by ~1–2px.
- Lawyer account table: 13px -> 14px.

Geometry, source widths, margins, raster scale, PNG output, page slicing and blank-page protection were not changed.
A realistic 12-row financial report still fits on one A4 landscape page in the automated rendering test.

## Cache
Service Worker cache version bumped to `moaqib-final-fix-02` so phones do not reuse FIX 01 runtime files.

## Core protection
Compared directly with FINAL FIX 01:
- Function inventory remains 133 / 133.
- Only these `app.js` functions differ:
  - `openTxDetails()` — presentation binding for the stall button.
  - `exportFinancialReport()` — typography only.
  - `exportCurrentTransactionPDF()` — typography only.
  - `triggerPDF()` — typography only.
- `toggleStallTx()`, PDF rendering engine, Supabase, sync, accounting calculations, transaction mutations, Vault, Backup and all other tested Core functions are unchanged.
