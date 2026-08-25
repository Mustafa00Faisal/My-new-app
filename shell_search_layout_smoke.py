from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])

def block(start, end):
    a=full.index(start); b=full.index(end,a); return full[a:b]
auth=block('<!-- ==========================================================\n     UI/UX REBUILD 11 — ACCESS GATE','<!-- ==========================================================\n     UI/UX REBUILD 11 — SYSTEM FEEDBACK LAYER')
feedback=block('<div id="toast-container"','<!-- عارض مستندات الخزنة -->')
nav=block('<!-- UI/UX REBUILD 11 — PRIMARY NAVIGATION -->','<!-- ==========================================================\n     V6 PRODUCTIVITY 05 — DAILY WORKSPACE')
search=block('<!-- ==========================================================\n     UI/UX REBUILD 11 — UNIVERSAL SEARCH DESK','<!-- ==========================================================\n     UI/UX REBUILD 04 — TRANSACTION WORKSPACE')
html=f'''<!doctype html><html dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild">{auth}{feedback}<main style="min-height:1200px"></main>{nav}{search}</body></html>'''
result='''<button class="mq-search-result is-stalled"><div class="mq-search-result-status"><i></i><span>متلكئة</span></div><div class="mq-search-result-copy"><span>شركة أرض البيطرة</span><h4>تأييد إلى الضريبة</h4><p><i></i>رؤى عبدالله <b>·</b> دائرة مسجل الشركات</p></div><div class="mq-search-result-money"><span>المتبقي</span><strong>10,000 <small>د.ع</small></strong><div><i style="width:40%"></i></div></div><div class="mq-search-result-foot"><span>23 آب</span><span class="is-followup">متابعة 25 آب</span><i></i></div></button>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        page.set_content(html,wait_until='domcontentloaded')
        # auth gate
        page.eval_on_selector('#supabase-login-modal',"e=>e.classList.remove('hidden')")
        am=page.evaluate('''() => {const r=document.querySelector('.mq-auth-shell').getBoundingClientRect();return {body:document.body.scrollWidth,w:r.width,right:r.right,left:r.left}}''')
        assert am['body']<=w+1 and am['w']<=w+1 and am['left']>=-1 and am['right']<=w+1,am
        if w==412:
            page.screenshot(path=str(root/'auth10_preview.png'),full_page=False)
        page.eval_on_selector('#supabase-login-modal',"e=>e.classList.add('hidden')")
        # dock
        dm=page.evaluate('''() => {const r=document.querySelector('.mq-dock').getBoundingClientRect();return {body:document.body.scrollWidth,w:r.width,left:r.left,right:r.right,bottom:innerHeight-r.bottom}}''')
        assert dm['body']<=w+1 and dm['w']<=w and dm['left']>=0 and dm['right']<=w+1,dm
        # navigation center
        page.eval_on_selector('#moreMenuModal',"e=>e.classList.add('active')")
        page.wait_for_timeout(300)
        nm=page.evaluate('''() => {const r=document.querySelector('.mq-nav-palette').getBoundingClientRect();return {w:r.width,h:r.height,body:document.body.scrollWidth,opacity:getComputedStyle(document.getElementById('moreMenuModal')).opacity}}''')
        assert nm['body']<=w+1 and nm['w']<=w and nm['h']<=h and float(nm['opacity'])>.9,nm
        page.eval_on_selector('#moreMenuModal',"e=>e.classList.remove('active')")
        # search
        page.eval_on_selector('#globalSearchModal',"e=>{e.classList.remove('hidden');e.classList.add('active')}")
        page.eval_on_selector('#global-search-results',f"e=>e.innerHTML={result!r}")
        page.wait_for_timeout(300)
        sm=page.evaluate('''() => {const shell=document.querySelector('.mq-search-shell').getBoundingClientRect(),res=document.querySelector('.mq-search-result').getBoundingClientRect();return {body:document.body.scrollWidth,w:shell.width,h:shell.height,rw:res.width,opacity:getComputedStyle(document.getElementById('globalSearchModal')).opacity}}''')
        assert sm['body']<=w+1 and sm['w']<=w and sm['h']<=h and sm['rw']<=w and float(sm['opacity'])>.9,sm
        page.eval_on_selector('#globalSearchModal',"e=>{e.classList.remove('active');e.classList.add('hidden')}")
        # dialogs
        page.eval_on_selector('#uiConfirm',"e=>e.classList.add('active')")
        cm=page.evaluate('''() => {const r=document.querySelector('#uiConfirm .mq-dialog-card').getBoundingClientRect();return {w:r.width,h:r.height,body:document.body.scrollWidth}}''')
        assert cm['body']<=w+1 and cm['w']<=w and cm['h']<=h,cm
        if w==412:
            page.eval_on_selector('#uiConfirm',"e=>e.classList.remove('active')")
            page.eval_on_selector('#globalSearchModal',"e=>{e.classList.remove('hidden');e.classList.add('active')}")
            page.eval_on_selector('#global-search-results',f"e=>e.innerHTML={result!r}")
            page.screenshot(path=str(root/'search10_preview.png'),full_page=False)
            page.eval_on_selector('#globalSearchModal',"e=>{e.classList.remove('active');e.classList.add('hidden')}")
            page.eval_on_selector('#moreMenuModal',"e=>e.classList.add('active')")
            page.wait_for_timeout(300)
            page.screenshot(path=str(root/'nav10_preview.png'),full_page=False)
        page.close()
    browser.close()
print('SHELL_SEARCH_LAYOUT_SMOKE PASS — 412px + 360px, auth/dock/nav/search/dialog no horizontal overflow')
