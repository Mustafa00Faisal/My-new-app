from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
start=full.index('<!-- ==========================================================\n     UI/UX REBUILD 06 — FINANCE COMMAND CENTER')
end=full.index('<!-- ==========================================================\n     UI/UX REBUILD 07 — RECORDS COMMAND CENTER',start)
finance=full[start:end]
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
doc=f'''<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild"><div id="app-shell" class="mq-shell">{finance}</div></body></html>'''
sample='''<article class="mq-ledger-account is-open"><header class="mq-ledger-account-head"><div class="mq-ledger-person"><span class="mq-ledger-avatar">M</span><div><small>ACCOUNT 123</small><h3>رؤى عبدالله موسى</h3><p>5 معاملات مرتبطة</p></div></div><span class="mq-ledger-state">مفتوح</span></header><div class="mq-ledger-balance-band"><div><span>الرصيد المطلوب تحصيله</span><strong>35,000 <small>د.ع</small></strong></div><div class="mq-ledger-rate"><span><b>63%</b> تحصيل</span><div><i style="width:63%"></i></div></div></div><div class="mq-ledger-stats"><div><span>الأتعاب</span><b>95,000</b></div><div class="is-paid"><span>المدفوع</span><b>60,000</b></div><div class="is-remaining"><span>المتبقي</span><b>35,000</b></div></div><footer class="mq-ledger-actions"><button>إيصال مالي</button><button class="is-primary">كشف الحساب</button></footer></article>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc,wait_until='domcontentloaded')
        page.eval_on_selector('#view-accounting',"e=>e.classList.add('active')")
        page.eval_on_selector('#accounting-list',f"(e)=>e.innerHTML={sample!r}")
        m=page.evaluate('''() => {const body=document.body,screen=document.querySelector('.mq-finance-screen'),cmd=document.querySelector('.mq-finance-command'),card=document.querySelector('.mq-ledger-account');return {inner:innerWidth,bodyScroll:body.scrollWidth,screen:screen.getBoundingClientRect().width,cmd:cmd.getBoundingClientRect().width,card:card.getBoundingClientRect().width,ledgerScroll:document.querySelector('.mq-ledger').scrollWidth,ledgerClient:document.querySelector('.mq-ledger').clientWidth,metricWidths:[...document.querySelectorAll('.mq-finance-metrics article')].map(x=>x.getBoundingClientRect().width)}}''')
        assert m['bodyScroll']<=width+1,m
        assert m['screen']<=width+.5 and m['cmd']<=width+.5 and m['card']<=width+.5,m
        assert m['ledgerScroll']<=m['ledgerClient']+1,m
        assert all(x>0 and x<=width for x in m['metricWidths']),m
        # Segmented control selected state visually differs.
        colors=page.evaluate('''() => {const a=document.querySelector('.mq-ledger-segments .active'),b=document.querySelectorAll('.mq-ledger-segments button')[1];return {ab:getComputedStyle(a).backgroundColor,bb:getComputedStyle(b).backgroundColor,ac:getComputedStyle(a).color,bc:getComputedStyle(b).color}}''')
        assert colors['ab']!=colors['bb'] or colors['ac']!=colors['bc'],colors
        if width==412:
            page.screenshot(path=str(root/'finance_mobile.png'),full_page=True)
        page.close()
    browser.close()
print('FINANCE_LAYOUT_SMOKE PASS — 412px + 360px, no horizontal overflow')
