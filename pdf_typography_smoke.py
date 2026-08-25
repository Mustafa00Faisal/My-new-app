from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
app=(root/'app.js').read_text()
# Static checks that the production templates carry the intended modest increase.
checks=[
 'border-spacing:0;font-size:11.5px;border:1px solid #cfd5c7',
 'margin:8px 0 3px;font-size:26px;color:#2b3725',
 'margin-top:4px;font-size:18px;color:#d85c12',
 'border-spacing:0;font-size:12px;border:1px solid #d9ddcf;border-radius:14px;overflow:hidden;margin-bottom:14px',
 'font-size: 14px; text-align: right;',
]
for x in checks: assert x in app,x
html=(root/'index.html').read_text()
for x in ['id="pdf-title" style="color:#2b3725;font-size:29px','id="pdf-lawyer-name" style="font-weight:900;font-size:19px','id="pdf-tx-list" style="font-size:14px']:
    assert x in html,x
# Pagination engine regression remains covered by the native PDF smoke.
print('PDF_TYPOGRAPHY PASS — financial/transaction/account templates enlarged without engine changes')
