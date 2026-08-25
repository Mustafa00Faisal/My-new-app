from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
full=(root/'index.html').read_text(encoding='utf-8')
css='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
a=full.index('<div id="mq-boot-screen"'); b=full.index('<!-- ==========================================================\n     UI/UX REBUILD 11 — ACCESS GATE',a)
boot=full[a:b]
html=f'''<!doctype html><html dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body class="mq-ui-rebuild">{boot}</body></html>'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(412,915),(360,800)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        page.set_content(html,wait_until='domcontentloaded')
        m=page.evaluate('''() => {const b=document.querySelector('.mq-boot-screen').getBoundingClientRect(),c=document.querySelector('.mq-boot-card').getBoundingClientRect();return {body:document.body.scrollWidth,bw:b.width,bh:b.height,cw:c.width,ch:c.height,status:document.querySelector('#mq-boot-status').textContent}}''')
        assert m['body']<=w+1 and m['bw']<=w+1 and m['bh']<=h+1 and m['cw']<=w and m['ch']<=h and m['status'],m
        page.eval_on_selector('#mq-boot-screen',"e=>e.classList.add('is-done')")
        page.wait_for_timeout(280)
        hidden=page.evaluate("getComputedStyle(document.querySelector('#mq-boot-screen')).visibility")
        assert hidden=='hidden',hidden
        page.close()
    browser.close()
print('FINAL_BOOT_LAYOUT_SMOKE PASS — 412px + 360px, no blank/overflow startup surface')
