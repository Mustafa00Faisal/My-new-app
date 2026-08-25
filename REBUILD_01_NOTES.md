# MOAQIB — UI/UX REBUILD 01

## Scope
- New design system foundation: Olive + Vibrant Orange + warm neutral surfaces.
- New mobile-first app shell and floating command dock.
- New page-header / surface / form / modal / auth visual language.
- PWA theme/background updated to the new identity.
- New matching PWA icons (192 / 512).
- PDF rendering and visual identity rebuilt.

## PDF fixes
- Removed dashed-border styling from the PDF template.
- PDF page raster export defaults to PNG instead of JPEG to avoid dotted/compression artifacts on thin lines.
- Render scale raised to 2.5.
- Financial report, transaction report and receipt/account statement adopt the Olive/Orange identity.
- Solid table rules and warm document background used throughout.

## Safety boundary
- V6 Core before the PDF section is byte-for-byte unchanged.
- V6 bootstrap after the PDF section is byte-for-byte unchanged.
- `styles.css`, `productivity.css`, and `productivity.js` are unchanged.
- All original HTML IDs and inline handlers are preserved.

See `AUDIT_REBUILD_01.md` for the full checks.
