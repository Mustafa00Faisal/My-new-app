from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
css=(root/'ui-foundation.css').read_text()+"\n"+(root/'ui-rebuild.css').read_text()
html=(root/'index.html').read_text()
start=html.index('<div class="mq-tx-command-overlay"')
end=html.index('<!-- ==========================================================',start)
frag=html[start:end]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in (360,412):
        page=b.new_page(viewport={'width':width,'height':915},device_scale_factor=1)
        page.set_content(f'''<!doctype html><html dir="rtl"><meta charset="utf-8"><style>{css}\nbody{{margin:0;min-height:100vh;background:#31402d}}</style><body>{frag}<script>document.getElementById('txActionSheet').classList.add('active')</script></body></html>''',wait_until='load')
        btn=page.locator('#btn-toggle-stall')
        def inside(a,b): return a['x']>=b['x']-1 and a['y']>=b['y']-1 and a['x']+a['width']<=b['x']+b['width']+1 and a['y']+a['height']<=b['y']+b['height']+1
        for title,sub,cls in [('إيقاف مؤقت','نقل المعاملة إلى حالة التلكؤ','is-stall'),('تفعيل المعاملة','إلغاء التلكؤ والعودة للعمل','is-reactivate')]:
            page.eval_on_selector('#btn-toggle-stall',f'e=>e.className="{cls}"')
            page.eval_on_selector('#btn-toggle-stall-title',f'e=>e.textContent={title!r}')
            page.eval_on_selector('#btn-toggle-stall-subtitle',f'e=>e.textContent={sub!r}')
            box=btn.bounding_box(); tb=page.locator('#btn-toggle-stall-title').bounding_box(); sb=page.locator('#btn-toggle-stall-subtitle').bounding_box()
            assert box and tb and sb and inside(tb,box) and inside(sb,box),(width,title,box,tb,sb)
            fs=float(page.locator('#btn-toggle-stall-title').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)'))
            assert 8.5 <= fs <= 12, fs
        assert page.evaluate('document.documentElement.scrollWidth') <= width + 1
        page.close()
    b.close()
print('TX_STALL_LAYOUT PASS — stable two-line control at 360/412px, no overflow')
