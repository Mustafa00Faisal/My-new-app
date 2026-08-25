from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
start=full.index('<!-- ==========================================================\n     V6 PRODUCTIVITY 05 — DAILY WORKSPACE')
end=full.index('<!-- ==========================================================\n     UI/UX REBUILD 09 — ACTION LAUNCHPAD',start)
block=full[start:end]
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
doc=f'<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild">{block}</body></html>'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc,wait_until='domcontentloaded')
        page.evaluate("""() => {
          const o=document.getElementById('mqDailyWorkspace'); o.classList.add('active');
          const list=document.getElementById('mq-day-work-list');
          list.innerHTML=Array.from({length:30},(_,i)=>`<article class="mq-day-card ${i<2?'is-critical':''}"><button class="mq-day-card-main"><span class="mq-day-rank">${String(i+1).padStart(2,'0')}</span><span class="mq-day-card-copy"><span class="mq-day-category">متابعة · اليوم</span><strong>معاملة اختبار يوم العمل رقم ${i+1}</strong><small>شركة اختبار — محامٍ تجريبي</small><em>سبب متابعة واضح وقابل للقراءة</em></span><i>›</i></button><div class="mq-day-card-actions"><button><span>فتح</span></button><button class="is-success"><span>إنجاز</span></button></div></article>`).join('');
        }""")
        page.wait_for_timeout(260)
        m=page.evaluate("""() => {const o=document.getElementById('mqDailyWorkspace'),s=o.querySelector('.mq-productivity-sheet'),l=document.getElementById('mq-day-work-list'); const r=s.getBoundingClientRect(); return {overlay:getComputedStyle(o).opacity,pointer:getComputedStyle(o).pointerEvents,width:r.width,height:r.height,bodyWidth:document.documentElement.scrollWidth,viewport:innerWidth,listScroll:l.scrollHeight,listClient:l.clientHeight,border:getComputedStyle(s).borderRadius};}""")
        assert float(m['overlay'])>.9 and m['pointer']=='auto',m
        assert m['width']<=width+1 and m['bodyWidth']<=width+1,m
        assert m['listScroll']>m['listClient'],m
        if width<=700: assert abs(m['height']-height)<2,m
        page.close()
    browser.close()
print('DAILY_COMMAND_LAYOUT_SMOKE PASS — 412px + 360px, full-screen mobile desk, scrollable work list')
