from pathlib import Path
from playwright.sync_api import sync_playwright
import re
root=Path(__file__).parent
app=(root/'app.js').read_text(encoding='utf-8')
start=app.index('        async function preparePdfElement(element)')
end=app.index('        async function exportCurrentTransactionPDF()', start)
funcs=app[start:end]

def sample(rows=2, width=794):
    trs=''.join(f'<tr><td style="padding:10px;border:1px solid #ddd">تصديق {i+1}</td><td style="border:1px solid #ddd">شركة أرض البيطرة</td><td style="border:1px solid #ddd">رؤى عبدالله موسى</td><td style="border:1px solid #ddd">10,000 د.ع</td></tr>' for i in range(rows))
    return f'''<div id="pdf" dir="rtl" style="width:{width}px;background:#f7f3ea;color:#20261d;padding:30px;font-family:Tahoma,Arial,sans-serif;box-sizing:border-box"><div style="border:2px solid #39482f;border-radius:22px;overflow:hidden;background:#fffdf8"><div style="height:9px;background:linear-gradient(90deg,#f47a1f,#65734f)"></div><div style="padding:28px 30px"><div style="display:flex;justify-content:space-between;border-bottom:2px solid #d9ddcf;padding-bottom:18px;margin-bottom:18px"><div><span style="color:#d85c12;font-weight:900">FINANCE / MOAQIB</span><h1 style="margin:8px 0;font-size:24px;color:#2b3725">التقرير المالي الشامل</h1><p>٢٥/٨/٢٠٢٦ ١:٤٨ م</p></div><div style="text-align:left"><strong>جهة تجريبية بغداد</strong><p>بغداد - 07506137839</p></div></div><table style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr style="background:#39482f;color:white"><th style="padding:10px">المعاملة</th><th>الشركة</th><th>المحامي</th><th>الأتعاب</th></tr></thead><tbody>{trs}</tbody></table></div></div></div>'''

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':900,'height':1400})
    fake='''class FakePdf{constructor(){this.pages=1;this.images=[]}addPage(){this.pages++}addImage(d,t,x,y,w,h){this.images.push({page:this.pages,w,h,type:t})}save(name){window.__pdfResult={name,pages:this.pages,images:this.images}}}window.jspdf={jsPDF:FakePdf};'''
    doc=f'<!doctype html><html dir="rtl"><meta charset="utf-8"><body style="margin:0">{sample(2)}<script>{fake}\n{funcs}\n</script></body></html>'
    page.set_content(doc,wait_until='load')
    result=page.evaluate('''async()=>{await exportPdfElement(document.getElementById('pdf'),'test.pdf',{margin:.25,image:{type:'png',quality:1},raster:{scale:2.2},jsPDF:{orientation:'landscape'}});return {pdf:window.__pdfResult,h:document.getElementById('pdf').scrollHeight,w:document.getElementById('pdf').scrollWidth}}''')
    assert result['pdf']['pages']==1, result
    assert result['pdf']['images'] and result['pdf']['images'][0]['type']=='PNG', result

    # Realistic finance landscape: 12 rows at the A4-landscape source width should
    # stay on one page instead of spilling because of a portrait-width source.
    finance=browser.new_page(viewport={'width':1280,'height':1200})
    finance.set_content(f'<!doctype html><html dir="rtl"><meta charset="utf-8"><body style="margin:0">{sample(12,1123)}<script>{fake}\n{funcs}\n</script></body></html>',wait_until='load')
    finance_result=finance.evaluate('''async()=>{await exportPdfElement(document.getElementById('pdf'),'finance.pdf',{margin:.25,image:{type:'png',quality:1},raster:{scale:2.2},jsPDF:{orientation:'landscape'}});return window.__pdfResult}''')
    assert finance_result['pages']==1, finance_result
    finance.close()

    # Native Arabic raster image for visual/manual regression.
    page.evaluate('''async()=>{const c=await renderPdfElementNative(document.getElementById('pdf'),2);c.id='nativeOut';document.body.appendChild(c)}''')
    page.locator('#nativeOut').screenshot(path=str(root/'_pdf_native_preview.png'))
    import base64
    data=page.evaluate("document.getElementById('nativeOut').toDataURL('image/png')")
    (root/'_pdf_native_raw.png').write_bytes(base64.b64decode(data.split(',',1)[1]))

    page2=browser.new_page(viewport={'width':900,'height':1600})
    doc2=f'<!doctype html><html dir="rtl"><meta charset="utf-8"><body style="margin:0">{sample(36)}<script>{fake}\n{funcs}\n</script></body></html>'
    page2.set_content(doc2,wait_until='load')
    result2=page2.evaluate('''async()=>{await exportPdfElement(document.getElementById('pdf'),'long.pdf',{margin:.25,image:{type:'png',quality:1},raster:{scale:2.2},jsPDF:{orientation:'landscape'}});return window.__pdfResult}''')
    assert result2['pages']>=2, result2
    assert len(result2['images'])==result2['pages'], result2
    assert all(x['h']>5 for x in result2['images']), result2
    page.close(); page2.close(); browser.close()
print('PDF_NATIVE_SMOKE PASS — native RTL raster, realistic 12-row landscape = 1 page, long report paginated without empty image pages')
