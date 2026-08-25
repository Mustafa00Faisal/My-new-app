# MOAQIB UI/UX REBUILD 04 — Transaction Workspace

## Scope
Transaction Workspace rebuilt from zero as one continuous scroll surface. No fixed header/body split and no hidden tab panels remain.

## New ownership
- `mq-case-*` owns all Transaction Workspace presentation.
- Core DOM IDs (`det-*`, transaction inputs) remain explicit contracts.
- Workspace jump controls scroll to sections; they do not hide content.

## Cleanup performed
- Removed old `.v6-workspace-*`, `.v6-route-*`, `.v6-payment-*`, `.v6-history-*`, `.v6-tx-action-*` and related Transaction Workspace CSS from `ui-redesign.css`.
- Removed old Tailwind-generated note/follow-up/payment/timeline markup from `app.js`; renderers now emit `mq-case-*` components.
- Renamed Transaction Workspace input IDs from `v6-*` to neutral `tx-*` contracts and updated Core actions accordingly.
- Removed the old tab state helper; `navigateTxWorkspace()` is scroll-only.

## Core safety boundary
No Supabase/Auth/Cloud Sync, schema/migration, payment math, transaction mutations, backup/restore, Vault or PDF engine logic is changed by this stage. Mutation functions continue to use existing audited helpers.

## Maintenance rule
Do not reintroduce hidden workspace panels or legacy `v6-workspace-*` presentation. New workspace presentation belongs only to `ui-rebuild.css` under REBUILD 04.
