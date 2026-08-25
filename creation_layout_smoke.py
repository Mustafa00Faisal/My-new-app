from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
start=full.index('<!-- ==========================================================\n     UI/UX REBUILD 05 — TRANSACTION CREATION STUDIO')
end=full.index('<!-- 3. UI/UX REBUILD 03',start)
create=full[start:end]
# Pull the new picker and quick entity forms for modal sizing checks.
picker_start=full.index('<!-- UI/UX REBUILD 05 — UNIFIED PICKER -->')
picker_end=full.index('<!-- نافذة التأكيد',picker_start)
picker=full[picker_start:picker_end]
forms_start=full.index('<!-- ==========================================================\n     UI/UX REBUILD 05 — QUICK ENTITY FORMS')
forms_end=full.index('<!-- ==========================================================\n     UI/UX REBUILD 11 — UNIVERSAL SEARCH DESK',forms_start)
forms=full[forms_start:forms_end]
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
doc=f'''<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild"><div id="app-shell" class="mq-shell">{create}</div>{picker}{forms}</body></html>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc, wait_until='domcontentloaded')
        page.eval_on_selector('#view-newTx', "e=>e.classList.add('active')")
        metrics=page.evaluate("""() => {
          const s=document.querySelector('.mq-create-screen');
          const body=document.body;
          const depts=[...document.querySelectorAll('.mq-create-dept')].map(e=>e.getBoundingClientRect().width);
          const fields=[...document.querySelectorAll('.mq-create-selector,.mq-create-text-field input,.mq-create-money-input input')].map(e=>e.getBoundingClientRect().width);
          return {screenWidth:s.getBoundingClientRect().width, bodyScroll:body.scrollWidth, inner:innerWidth, depts, fields, summary:document.querySelector('.mq-create-summary-card').getBoundingClientRect().width};
        }""")
        assert metrics['screenWidth'] <= width + .5, metrics
        assert metrics['bodyScroll'] <= width + 1, metrics
        assert all(x > 0 and x <= width for x in metrics['depts']), metrics
        assert all(x > 0 and x <= width for x in metrics['fields']), metrics
        assert metrics['summary'] <= width, metrics
        # Department selected state must be visually distinct.
        selected=page.evaluate("""() => {const e=document.querySelector('.mq-create-dept:has(input:checked)');const u=document.querySelectorAll('.mq-create-dept')[1];return {selectedBg:getComputedStyle(e).backgroundColor,otherBg:getComputedStyle(u).backgroundColor,selectedBorder:getComputedStyle(e).borderColor,otherBorder:getComputedStyle(u).borderColor}}""")
        assert selected['selectedBg'] != selected['otherBg'] or selected['selectedBorder'] != selected['otherBorder'], selected
        # Picker layout.
        page.evaluate("""() => {const m=document.getElementById('customSelectModal');m.style.display='flex';const sh=document.getElementById('customSelectContent');sh.classList.remove('is-closed');sh.innerHTML += '<div style="height:180px"></div>'; }""")
        picker_m=page.evaluate("""() => {const sh=document.getElementById('customSelectContent');return {w:sh.getBoundingClientRect().width,scroll:sh.scrollWidth,client:sh.clientWidth}}""")
        assert picker_m['w'] <= width + .5 and picker_m['scroll'] <= picker_m['client']+1, picker_m
        page.evaluate("document.getElementById('customSelectModal').style.display='none'")
        # Entity form layout.
        page.evaluate("""() => {const m=document.getElementById('addCompanyModal');m.style.display='flex';document.getElementById('addCompanyContent').classList.remove('is-closed')}""")
        form_m=page.evaluate("""() => {const sh=document.getElementById('addCompanyContent');return {w:sh.getBoundingClientRect().width,scroll:sh.scrollWidth,client:sh.clientWidth}}""")
        assert form_m['w'] <= width + .5 and form_m['scroll'] <= form_m['client']+1, form_m
        page.close()
    browser.close()
print('CREATION_LAYOUT_SMOKE PASS — 412px + 360px, creation studio + picker + forms, no horizontal overflow')
