from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
start=full.index('<!-- ==========================================================\n     UI/UX REBUILD 04 — TRANSACTION WORKSPACE')
end=full.index('<!-- ==========================================================\n     UI/UX REBUILD 05 — ROUTE UPDATE FORM',start)
block=full[start:end]
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
doc=f'<!doctype html><html class="light" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild">{block}</body></html>'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width,height in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_content(doc, wait_until='domcontentloaded')
        page.evaluate("""() => {
          const m=document.getElementById('txDetailsModal'); m.style.display='flex'; m.classList.add('active');
          document.getElementById('det-type').textContent='تجديد إجازة شركة ذات اسم طويل للاختبار';
          document.getElementById('det-comp').textContent='شركة رواسي المستقبل للتجارة والمقاولات العامة';
          document.getElementById('det-lawyer').textContent='مصطفى فيصل عبود';
          document.getElementById('det-dept').textContent='دائرة تسجيل الشركات';
          document.getElementById('det-stations').innerHTML='<div style="height:420px"></div>';
          document.getElementById('det-payments-list').innerHTML='<div style="height:250px"></div>';
          document.getElementById('det-followups-list').innerHTML='<div style="height:250px"></div>';
          document.getElementById('det-notes-list').innerHTML='<div style="height:250px"></div>';
          document.getElementById('det-timeline-list').innerHTML='<div style="height:350px"></div>';
        }""")
        metrics=page.evaluate("""() => { const s=document.querySelector('.mq-case-scroll'), w=document.querySelector('.mq-case-workspace'), t=document.querySelector('.mq-case-toolbar'); return {scrollHeight:s.scrollHeight,clientHeight:s.clientHeight,scrollWidth:s.scrollWidth,clientWidth:s.clientWidth,workspaceWidth:w.getBoundingClientRect().width,toolbarPosition:getComputedStyle(t).position}; }""")
        assert metrics['scrollHeight'] > metrics['clientHeight'] + 800, metrics
        assert metrics['scrollWidth'] <= metrics['clientWidth'] + 1, metrics
        assert metrics['workspaceWidth'] <= width + 0.5, metrics
        assert metrics['toolbarPosition'] not in ('fixed','sticky'), metrics
        endpos=page.evaluate("""() => { const s=document.querySelector('.mq-case-scroll'); s.style.scrollBehavior='auto'; s.scrollTop=s.scrollHeight; return {top:s.scrollTop,max:s.scrollHeight-s.clientHeight}; }""")
        assert abs(endpos['top']-endpos['max']) < 2, endpos
        page.evaluate("document.getElementById('txActionSheet').classList.add('active')")
        page.wait_for_timeout(320)
        action=page.evaluate("""() => { const o=document.getElementById('txActionSheet'), sh=o.querySelector('.mq-tx-command'); return {opacity:getComputedStyle(o).opacity,pointer:getComputedStyle(o).pointerEvents,transform:getComputedStyle(sh).transform}; }""")
        assert float(action['opacity']) > .9 and action['pointer']=='auto', action
        page.close()
    browser.close()
print('WORKSPACE_LAYOUT_SMOKE PASS — 412px + 360px, one scroll surface, no horizontal overflow')
