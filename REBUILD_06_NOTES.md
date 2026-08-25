# MOAQIB UI/UX REBUILD 06 — Finance Command Center

## Scope
- Rebuilt `view-accounting` from zero as a Finance Command Center using `mq-finance-*` / `mq-ledger-*`.
- Rebuilt the lawyer account renderer inside `renderAccounting()` with the same audited V6 accounting data scope and helpers.
- Added a presentation-only collection-rate pulse to `renderAdvancedAccounting()`; no financial formula was replaced.
- Kept PDF/receipt/report functions unchanged.

## Financial scope contract
- **Lawyer ledger (`acc-total-dues` and account cards):** preserves the existing V6 rule: `active + completed`.
- **Full portfolio metrics and financial export:** preserves existing rule: `active + stalled + completed`.
- The new UI states this difference explicitly instead of silently making the totals look inconsistent.
- Do not merge the two scopes during future maintenance without an explicit business-rule decision.

## Legacy cleanup
Removed runtime presentation for this screen: `v6-finance-*`, `v6-accounting-*`, `v6-ledger-*`, and accounting use of `v6-empty-state`. `v6-empty-state` itself remains temporarily because Archive still uses it until its rebuild stage.

## Core safety
Do not change `getPaidAmount()`, `getRemainingAmount()`, payment mutation logic, Supabase/Auth/Sync, Backup/Vault, or PDF business rules as part of finance presentation maintenance.

## PWA asset repair discovered during audit
- `index.html`, `manifest.webmanifest`, and `service-worker.js` already referenced `icons/icon-192.png` and `icons/icon-512.png`, but the files were absent from the package.
- Added both PNG assets using the new Olive/Orange visual identity.
- This is an asset-completeness fix only; no PWA routing/cache logic or manifest contract was changed.
