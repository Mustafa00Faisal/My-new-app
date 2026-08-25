from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
ss=full.index('<!-- ==========================================================\n     UI/UX REBUILD 09 — CONTROL OS')
se=full.index('<!-- UI/UX REBUILD 11 — PRIMARY NAVIGATION -->',ss)
settings=full[ss:se]
qs=full.index('<!-- ==========================================================\n     UI/UX REBUILD 09 — ACTION LAUNCHPAD')
qe=full.index('<!-- ==========================================================\n     UI/UX REBUILD 05 — QUICK ENTITY FORMS',qs)
quick=full[qs:qe]
doc=f'''<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild"><main>{settings}</main>{quick}</body></html>'''
entity='''<article class="mq-directory-card"><span class="mq-directory-avatar"><i class="fa-solid fa-user-tie"></i></span><span class="mq-directory-copy"><small>عميل / محامي</small><b>رؤى عبدالله موسى</b><em>3 شركة · 5 معاملة</em></span><button class="mq-directory-delete is-locked"><i class="fa-solid fa-lock"></i></button></article>'''
company='''<article class="mq-directory-card is-company"><span class="mq-directory-avatar"><i class="fa-regular fa-building"></i></span><span class="mq-directory-copy"><small>رؤى عبدالله موسى</small><b>شركة أرض البيطرة</b><em>4 معاملة · 2 مستند</em></span><button class="mq-directory-delete is-locked"><i class="fa-solid fa-lock"></i></button></article>'''
case='''<button type="button" class="mq-launch-case is-stalled"><span class="mq-launch-case-state">متلكئة</span><span class="mq-launch-case-copy"><strong>حجز نطاق</strong><small>شركة سنام شط العرب — رؤى عبدالله</small></span><span class="mq-launch-case-open"><i class="fa-solid fa-arrow-left"></i></span></button>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc,wait_until='domcontentloaded')
        page.eval_on_selector('#view-settings',"e=>e.classList.add('active')")
        # Control OS base + entity panel
        page.eval_on_selector('[data-settings-panel="profile"]',"e=>e.classList.remove('active')")
        page.eval_on_selector('[data-settings-panel="entities"]',"e=>e.classList.add('active')")
        page.eval_on_selector('#settings-lawyers-list',f"e=>e.innerHTML={entity!r}")
        page.eval_on_selector('#settings-companies-list',f"e=>e.innerHTML={company!r}")
        cm=page.evaluate('''() => {const s=document.querySelector('.mq-control-screen'),h=document.querySelector('.mq-control-command'),n=document.querySelector('.mq-control-nav'),d=document.querySelector('.mq-directory-columns');return {body:document.body.scrollWidth,sw:s.getBoundingClientRect().width,hw:h.getBoundingClientRect().width,nw:n.getBoundingClientRect().width,dw:d.getBoundingClientRect().width}}''')
        assert cm['body']<=width+1,cm
        assert all(0<cm[k]<=width+.5 for k in ['sw','hw','nw','dw']),cm
        # system panel controls remain reachable and within width
        page.eval_on_selector('[data-settings-panel="entities"]',"e=>e.classList.remove('active')")
        page.eval_on_selector('[data-settings-panel="system"]',"e=>e.classList.add('active')")
        sm=page.evaluate('''() => ({body:document.body.scrollWidth,console:[...document.querySelectorAll('.mq-system-console')].map(x=>x.getBoundingClientRect().width),danger:document.querySelector('.mq-danger-console').getBoundingClientRect().width})''')
        assert sm['body']<=width+1 and all(0<x<=width+.5 for x in sm['console']) and 0<sm['danger']<=width+.5,sm
        # Action Launchpad is centered and no longer a bottom sheet.
        page.eval_on_selector('#mqQuickActions',"e=>e.classList.add('active')")
        page.wait_for_timeout(240)
        lm=page.evaluate('''() => {const o=document.getElementById('mqQuickActions'),s=document.querySelector('.mq-launch-stage'),r=s.getBoundingClientRect();return {body:document.body.scrollWidth,w:r.width,h:r.height,top:r.top,bottom:innerHeight-r.bottom,opacity:getComputedStyle(o).opacity,matrix:getComputedStyle(document.querySelector('.mq-launch-matrix')).gridTemplateColumns}}''')
        assert lm['body']<=width+1 and lm['w']<=width and lm['h']<=height, lm
        assert float(lm['opacity'])>.9 and lm['top']>0 and lm['bottom']>0, lm
        # centered-modal evidence: both top and bottom gaps exist; not anchored bottom sheet.
        assert abs(lm['top']-lm['bottom']) < max(80,height*.18), lm
        page.eval_on_selector('#mqQuickActions',"e=>e.classList.remove('active')")
        page.eval_on_selector('#mqQuickPicker',"e=>e.classList.add('active')")
        page.eval_on_selector('#mq-quick-picker-list',f"e=>e.innerHTML={case!r}")
        pm=page.evaluate('''() => {const s=document.querySelector('.mq-launch-picker'),r=s.getBoundingClientRect(),row=document.querySelector('.mq-launch-case').getBoundingClientRect();return {body:document.body.scrollWidth,w:r.width,h:r.height,row:row.width}}''')
        assert pm['body']<=width+1 and pm['w']<=width and pm['h']<=height and pm['row']<=width,pm
        if width==412:
            page.eval_on_selector('#mqQuickPicker',"e=>e.classList.remove('active')")
            page.eval_on_selector('#mqQuickActions',"e=>e.classList.add('active')")
            page.screenshot(path=str(root/'launchpad_mobile.png'),full_page=True)
            page.eval_on_selector('#mqQuickActions',"e=>e.classList.remove('active')")
            page.wait_for_timeout(260)
            page.eval_on_selector('[data-settings-panel="system"]',"e=>e.classList.remove('active')")
            page.eval_on_selector('[data-settings-panel="profile"]',"e=>e.classList.add('active')")
            page.screenshot(path=str(root/'control_mobile.png'),full_page=True)
        page.close()
    browser.close()
print('CONTROL_QUICK_LAYOUT_SMOKE PASS — 412px + 360px, centered launchpad + Control OS no horizontal overflow')
