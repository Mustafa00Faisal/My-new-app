# MOAQIB UI/UX REBUILD 02 — Command Home

## Scope
- Rebuilt Home/Dashboard DOM from zero.
- Preserved V6 data IDs and all existing actions.
- Replaced old white-card dashboard hierarchy with Command Hero, Work Pulse, Finance Center, Today Board, Follow-up Stream, Quick Actions and Performance panel.
- Updated Home chart identity to Orange + Olive.

## Legacy cleanup performed
The following presentation code was **deleted**, not overridden:
- Legacy `.v6-balance-*` Dashboard CSS.
- Legacy `.v6-stat-*` Dashboard CSS.
- Legacy `.v6-attention-*` Home CSS.
- Legacy `.v6-primary-action-card` Home CSS.
- Old `.mq-morning-brief`, `.mq-quick-launch`, old home priority-card presentation.
- Old Tailwind-heavy follow-up rows emitted by `renderV6Dashboard()`.

## Preserved contracts
Do not remove/rename without changing Core references:
`home-weekly-profit`, `home-active-count`, `home-stalled-count`, `home-lawyers-count`, `home-companies-count`, `v6-overdue-count`, `v6-today-count`, `v6-outstanding`, `v6-followups-dashboard`, `mq-needs-attention-count`, `mq-priority-list`, `performanceChart`, runtime/notification IDs.

## Safety rule for future cleanup
A legacy selector/function may be deleted only after repository-wide reference search proves it is presentation-only and unused by live DOM. Core transaction/accounting/Supabase/migration functions are never removed as part of UI cleanup.
