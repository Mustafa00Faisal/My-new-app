# MOAQIB UI/UX REBUILD 03 — Case Command Center

## Scope
- Rebuilt the entire transaction-center DOM from zero.
- Rebuilt transaction cards from zero as `mq-case-*` components.
- Preserved all transaction status counts, search, mode switching, advanced search, create action and `openTxDetails()` behavior.
- Financial values remain derived only from `getPaidAmount()` / `getRemainingAmount()`.

## Legacy code physically removed
- `view-stalled`, `search-stalled`, and `stalled-list` hidden compatibility DOM.
- Legacy `v6-hub-*` Transaction Center CSS.
- Legacy `v6-transaction-card` and `v6-tx-*` Transaction Card CSS.
- The shared `v6-empty-state` selector is intentionally retained because Archive/Finance still use it; it is not used by the new Case Center.
- Old hidden stalled-list rendering branch in `renderAll()`.
- Old stalled search/render branch in `filterTransactions()`.
- Dead `v6-transaction-card` containment selector in `productivity.css`.

## Intentionally preserved contracts
- `view-active`, `transactions-hub`, `active-list`, `search-active`.
- `hub-count-all`, `hub-count-active`, `hub-count-stalled`, `hub-count-completed`.
- `hub-result-title`, `hub-result-subtitle`, `hub-result-count`.
- `transactionsHubMode`, `openTransactionsHub()`, `setTransactionsHubMode()`, `renderTransactionsHub()`, `renderTxList()`.
- `switchTab('stalled')` compatibility redirect remains logic-only and does not require old DOM.

## Maintenance rule
Do not re-introduce a second transaction list or a hidden stalled view. All status modes live in the one Case Command Center. Presentation classes for this screen are owned by `ui-rebuild.css`.
