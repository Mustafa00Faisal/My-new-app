from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
s=full.index('<!-- UI/UX REBUILD 08 — Analytics Command Center')
e=full.index('UI/UX REBUILD 09 — CONTROL OS',s)
analytics=full[s:e]
doc=f'''<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild"><main>{analytics}</main></body></html>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc,wait_until='domcontentloaded')
        page.eval_on_selector('#view-analytics',"e=>e.classList.add('active')")
        page.eval_on_selector('#analytics-completion-ring',"e=>e.style.setProperty('--mq-progress','216deg')")
        page.eval_on_selector('#analytics-collection-bar',"e=>e.style.width='62%'")
        page.eval_on_selector('#analytics-top-clients',"e=>e.innerHTML='<article class=\"mq-analytics-rank-row\"><div class=\"mq-analytics-rank-pos\"><small>#</small><strong>1</strong></div><div class=\"mq-analytics-rank-copy\"><span>شركة</span><strong>شركة أرض البيطرة للتجارة العامة</strong><small>5 معاملات</small></div><div class=\"mq-analytics-rank-value\"><span>إجمالي الأتعاب</span><strong>35,000</strong><small>د.ع</small></div></article>'")
        m=page.evaluate('''() => ({body:document.body.scrollWidth,inner:innerWidth,view:document.querySelector('.mq-analytics-view').getBoundingClientRect().width,command:document.querySelector('.mq-analytics-command').getBoundingClientRect().width,score:document.querySelector('.mq-analytics-score').getBoundingClientRect().width,collection:document.querySelector('.mq-analytics-collection').getBoundingClientRect().width,chart:[...document.querySelectorAll('.mq-analytics-chart-card')].map(x=>x.getBoundingClientRect().width),rank:document.querySelector('.mq-analytics-rank-row').getBoundingClientRect().width,ring:getComputedStyle(document.querySelector('.mq-analytics-ring')).backgroundImage})''')
        assert m['body']<=width+1,m
        assert all(v<=width+.5 for v in [m['view'],m['command'],m['score'],m['collection'],m['rank'],*m['chart']]),m
        assert 'conic-gradient' in m['ring'],m
        if width==412: page.screenshot(path=str(root/'analytics_mobile.png'),full_page=True)
        page.close()
    browser.close()
print('ANALYTICS_LAYOUT_SMOKE PASS — 412px + 360px, no horizontal overflow')
