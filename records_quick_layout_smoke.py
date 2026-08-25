from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
rs=full.index('<!-- ==========================================================\n     UI/UX REBUILD 07 — RECORDS COMMAND CENTER')
re=full.index('<!-- UI/UX REBUILD 08 — Analytics Command Center',rs)
records=full[rs:re]
qs=full.index('<!-- ==========================================================\n     UI/UX REBUILD 09 — ACTION LAUNCHPAD')
qe=full.index('<!-- ==========================================================\n     UI/UX REBUILD 05 — QUICK ENTITY FORMS',qs)
quick=full[qs:qe]
lightbox=str(BeautifulSoup(full,'html.parser').find(id='lightboxModal'))
doc=f'''<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild"><div id="app-shell" class="mq-shell">{records}</div>{quick}{lightbox}</body></html>'''
sample_archive='''<button class="mq-archive-entry has-balance"><span class="mq-archive-state">✓</span><span class="mq-archive-entry-main"><small>شركة أرض البيطرة</small><b>تصديق عقد شركة</b><em>رؤى عبدالله موسى</em></span><span class="mq-archive-entry-finance"><time>25/8/2026</time><strong>10,000 د.ع</strong><span><i style="width:65%"></i></span></span><i class="mq-archive-arrow">‹</i></button>'''
sample_vault='''<article class="mq-vault-file"><button class="mq-vault-preview"><div style="width:100%;height:100%;background:#d8d6cc"></div><span>↗</span><small>DOCUMENT 01</small></button><div class="mq-vault-file-meta"><div><span>محفوظ في الخزنة</span><strong>25/8/2026</strong></div><button>×</button></div></article>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc,wait_until='domcontentloaded')
        page.eval_on_selector('#view-archive',"e=>e.classList.add('active')")
        page.eval_on_selector('#archive-list',f"e=>e.innerHTML={sample_archive!r}")
        page.eval_on_selector('#vault-gallery',f"e=>e.innerHTML={sample_vault!r}")
        metrics=page.evaluate('''() => ({inner:innerWidth,body:document.body.scrollWidth,screen:document.querySelector('.mq-records-screen').getBoundingClientRect().width,command:document.querySelector('.mq-records-command').getBoundingClientRect().width,entry:document.querySelector('.mq-archive-entry').getBoundingClientRect().width,vault:document.querySelector('.mq-vault-file').getBoundingClientRect().width})''')
        assert metrics['body']<=width+1,metrics
        assert all(metrics[k]<=width+.5 for k in ['screen','command','entry','vault']),metrics
        # tab switch visual differentiation
        active=page.evaluate("getComputedStyle(document.querySelector('.mq-records-mode .active')).backgroundColor")
        inactive=page.evaluate("getComputedStyle(document.querySelectorAll('.mq-records-mode button')[1]).backgroundColor")
        assert active!=inactive,(active,inactive)
        # quick command must be fully usable and scroll within viewport
        page.eval_on_selector('#mqQuickActions',"e=>e.classList.add('active')")
        page.wait_for_timeout(260)
        qm=page.evaluate('''() => {const sh=document.querySelector('.mq-launch-stage'),ov=document.getElementById('mqQuickActions');return {sw:sh.getBoundingClientRect().width,sh:sh.getBoundingClientRect().height,body:document.body.scrollWidth,op:getComputedStyle(ov).opacity,buttons:[...sh.querySelectorAll('button')].map(x=>x.getBoundingClientRect().width)}}''')
        assert qm['sw']<=width+.5 and qm['sh']<=height+.5 and qm['body']<=width+1,qm
        assert float(qm['op'])>.9 and all(x>0 and x<=width for x in qm['buttons']),qm
        page.eval_on_selector('#mqQuickActions',"e=>e.classList.remove('active')")
        page.eval_on_selector('#mqQuickPicker',"e=>e.classList.add('active')")
        page.eval_on_selector('#mq-quick-picker-list',"e=>e.innerHTML='<button class=\"mq-launch-case\"><span class=\"mq-launch-case-state\">جارية</span><span class=\"mq-launch-case-copy\"><strong>تصديق</strong><small>شركة ألف — رؤى عبدالله</small></span><i>‹</i></button>'")
        pm=page.evaluate('''() => {const sh=document.querySelector('.mq-launch-picker');return {sw:sh.getBoundingClientRect().width,sh:sh.getBoundingClientRect().height,row:document.querySelector('.mq-launch-case').getBoundingClientRect().width,body:document.body.scrollWidth}}''')
        assert pm['sw']<=width+.5 and pm['sh']<=height+.5 and pm['row']<=width and pm['body']<=width+1,pm
        # Vault preview is part of the rebuilt Records experience.
        page.eval_on_selector('#mqQuickPicker',"e=>e.classList.remove('active')")
        page.eval_on_selector('#lightboxModal',"e=>{e.style.display='flex';e.classList.add('is-visible')}")
        page.eval_on_selector('#lightboxImage',"e=>e.classList.add('is-ready')")
        lm=page.evaluate('''() => {const l=document.getElementById('lightboxModal'),f=document.querySelector('.mq-vault-lightbox-frame');return {lw:l.getBoundingClientRect().width,lh:l.getBoundingClientRect().height,fw:f.getBoundingClientRect().width,fh:f.getBoundingClientRect().height,body:document.body.scrollWidth}}''')
        assert lm['lw']<=width+.5 and lm['lh']<=height+.5 and lm['fw']<=width and lm['fh']<=height and lm['body']<=width+1,lm
        if width==412:
            page.screenshot(path=str(root/'records_quick_mobile.png'),full_page=True)
        page.close()
    browser.close()
print('RECORDS_QUICK_LAYOUT_SMOKE PASS — 412px + 360px, Records/Vault/Quick Actions no horizontal overflow')
