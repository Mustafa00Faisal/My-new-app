# MOAQIB UI/UX REBUILD 07 — Records Command Center + Quick Command

## Goal
Replace the remaining Records/Vault interface and the global Quick Actions launcher with native components from the new Olive + Vibrant Orange design system. This stage is a structural UI replacement, not a recolor.

## What was rebuilt
- Records Command Center (`mq-records-*`): dark Olive command header, live record counters, and a new two-mode navigation model.
- Completion Ledger (`mq-archive-*`): completed transactions are rendered as compact archival entries with company, type, lawyer, completion date, remaining balance, and collection progress.
- Company Vault (`mq-vault-*`): company selector, upload command, document count, document gallery, empty states, and secure full-screen preview.
- Quick Command Deck (`mq-quick-command-*`): the launcher shown from the center action button is now a dedicated command surface with one primary Create action and four operational actions.
- Quick Action Picker (`mq-action-picker-*`): transaction selection after Follow-up / Payment / Note / Document now shares the new visual language.

## Core contracts intentionally preserved
- `view-archive`, `archive-search`, `archive-list`, `vault-company-select`, `vault-file-upload`, `vault-gallery`.
- `mqQuickActions`, `mqQuickPicker`, `mq-quick-picker-search`, `mq-quick-picker-list`.
- `renderArchive()`, `renderVault()`, `handleVaultUpload()`, `reqDeleteVaultItem()`, `openVaultLightbox()`.
- Quick action routing through `beginQuickAction()` and `chooseQuickTransaction()`.
- Vault Base64 storage and existing image compression limits.

## Maintenance rules after REBUILD 07
1. Do not reintroduce `v6-records-*`, `v6-record-*`, `v6-vault-*`, `v6-empty-state`, or the old Quick Actions card families.
2. Any new record/vault state belongs in `ui-rebuild.css` under REBUILD 07 components.
3. Do not duplicate Quick Action mutation logic. The launcher must keep routing into the audited V6 functions.
4. Archive filtering must remain presentation-only; never mutate or sort `db.transactions` in place.
5. Vault image storage remains Base64 until a future data-model migration is explicitly designed and audited.

## Validation summary
- Records/Vault functional smoke: PASS.
- Records/Vault/Quick Actions 360px + 412px layout smoke: PASS.
- Vault full-screen preview layout: PASS.
- All previous Transaction, Workspace, Creation and Finance regression smokes: PASS.
- Function diff against REBUILD 06 confirms Core containment.
