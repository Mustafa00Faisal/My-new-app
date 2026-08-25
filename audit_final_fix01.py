from pathlib import Path
import re, json, subprocess, hashlib, tinycss2
from PIL import Image
root=Path(__file__).resolve().parent
base=Path('/mnt/data/MOAQIB_FINAL')
checks=[]
def ok(name,cond,detail=''):
    checks.append((name,bool(cond),detail))
    print(('PASS' if cond else 'FAIL'),name,detail)
    if not cond: raise AssertionError(name+(' — '+detail if detail else ''))

def strip_comments(s):
    s=re.sub(r'/\*.*?\*/','',s,flags=re.S); s=re.sub(r'<!--.*?-->','',s,flags=re.S); return s

def extract_named(src,name):
    m=re.search(r'\bfunction\s+'+re.escape(name)+r'\s*\([^)]*\)\s*\{',src)
    if not m:return None
    brace=src.find('{',m.start());depth=0;quote=None;esc=False
    for i in range(brace,len(src)):
        c=src[i]
        if quote:
            if esc:esc=False
            elif c=='\\':esc=True
            elif c==quote:quote=None
            continue
        if c in "'\"`":quote=c
        elif c=='{':depth+=1
        elif c=='}':
            depth-=1
            if depth==0:return src[m.start():i+1]
    return None

# Syntax / DOM / CSS
for f in ['app.js','productivity.js','push-config.js','service-worker.js']:
    r=subprocess.run(['node','--check',str(root/f)],capture_output=True,text=True)
    ok('JS syntax '+f,r.returncode==0,(r.stderr or '').strip())
html=(root/'index.html').read_text()
ids=re.findall(r'\bid=["\']([^"\']+)["\']',html)
ok('HTML IDs unique',len(ids)==len(set(ids)),f'{len(ids)}/{len(set(ids))}')
js='\n'.join((root/f).read_text() for f in ['app.js','productivity.js','push-config.js','service-worker.js'])
refs=set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)',js));missing=sorted(refs-set(ids))
ok('DOM refs resolved',not missing,f'{len(refs)} refs; missing={missing}')
attrs=re.findall(r'\bon(?:click|input|change|submit|keydown|keyup|focus|blur)=["\']([^"\']+)["\']',html)
fn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',js));fn.update(re.findall(r'window\.([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\(?[^=\n]*=>)',js))
targets=[]
for a in attrs:targets+=re.findall(r'\b([A-Za-z_$][\w$]*)\s*\(',a)
ignore={'if','setTimeout','setInterval','String','Number','Boolean','Date','parseInt','parseFloat','confirm','alert','event','getElementById','click','focus'}
unresolved=sorted(set(targets)-fn-ignore)
ok('Inline handlers resolved',not unresolved,f'{len(attrs)} handlers; unresolved={unresolved}')
for f in ['ui-foundation.css','productivity.css','ui-rebuild.css']:
    rules=tinycss2.parse_stylesheet((root/f).read_text(),skip_whitespace=True,skip_comments=True)
    errs=[r for r in rules if getattr(r,'type',None)=='error']
    ok('CSS parse '+f,not errs,f'errors={len(errs)}')

# New Transaction Command Center / old action UI gone
runtime='\n'.join(strip_comments((root/f).read_text()) for f in ['index.html','app.js','ui-foundation.css','productivity.css','ui-rebuild.css'])
old_action=['mq-case-action-sheet','mq-case-action-grid','mq-case-secondary-actions','mq-case-priority-control','mq-case-action-head']
hits=[x for x in old_action if x in runtime]
ok('Old transaction action UI absent',not hits,str(hits))
ok('New transaction command center present',all(x in runtime for x in ['mq-tx-command-overlay','mq-tx-command-grid','mq-tx-command-priority','mq-tx-command-danger']))
ok('Transaction action contract preserved','id="txActionSheet"' in html and 'id="btn-toggle-stall"' in html)

# PDF engine hotfix
app=(root/'app.js').read_text(); prod=(root/'productivity.js').read_text(); foundation=(root/'ui-foundation.css').read_text()
ok('Native PDF RTL renderer present',all(x in app for x in ['renderPdfElementNative','pdfCloneWithCanvasImages','pdfSliceHasInk','foreignObject']))
ok('html2canvas runtime dependency removed','LIBRARIES.html2canvas' not in prod and "html2canvas:" not in prod and 'typeof window.html2canvas' not in prod)
ok('PDF no forced A4 min-height','min-height:1000px' not in html and 'min-height:930px' not in html and '#pdf-export-wrapper{position:fixed;left:0;top:0;width:794px;min-height:0;' in foundation)
ok('PDF PNG output retained',"image: { type: 'png', quality: 1 }" in app and "requestedType" in app)
ok('PDF trailing blank-page guard','pdfSliceHasInk' in app and 'while (sliceCanvases.length > 1' in app)
ok('PDF browser font stack used','font-family:Tahoma,Arial,sans-serif' in app and 'font-family:Tahoma,Arial,sans-serif' in html)

# Baseline core protection
ba=(base/'app.js').read_text(); bp=(base/'productivity.js').read_text()
critical=['normalizeDb','saveData','cloudSaveNow','cloudLoad','login','register','logout','supabaseLogout','createNewTransaction','getPaidAmount','getRemainingAmount','addTxPayment','addTxFollowUp','addTxNote','addStation','markTxStalled','completeTx','deleteTransaction','handleVaultUpload','exportData','importData','repairDatabase','renderAccounting','renderArchive','renderAnalyticsData','renderVault','openTxActionSheet','closeTxActionSheet','startTxAction','toggleStallTx']
for n in critical:
    ok('Core unchanged '+n,extract_named(ba,n)==extract_named(app,n))
# All code before financial PDF export remains byte identical.
marker='        async function exportFinancialReport(mode = \'all\') {'
ok('App pre-PDF region byte-identical',ba[:ba.index(marker)]==app[:app.index(marker)])

# Productivity only changed lazy PDF library requirement/wrapper.
prod_critical=['buildDailyWorkQueue','renderDailyWorkspace','renderQuickActions','renderQuickPicker','installPerformanceWrappers','ensurePdfLibraries']
for n in prod_critical[:4]:ok('Productivity core unchanged '+n,extract_named(bp,n)==extract_named(prod,n))

# Regression + new PDF smoke
smokes=[
 ('Transaction renderer',['node',str(root/'transaction_renderer_smoke.js')]),('Workspace renderer',['node',str(root/'workspace_renderer_smoke.js')]),
 ('Creation flow',['node',str(root/'creation_flow_smoke.js')]),('Entity forms',['node',str(root/'entity_forms_smoke.js')]),
 ('Finance functional',['node',str(root/'finance_smoke.js')]),('Records/Vault functional',['node',str(root/'records_vault_smoke.js')]),
 ('Analytics functional',['node',str(root/'analytics_smoke.js')]),('Control/Quick functional',['node',str(root/'control_quick_smoke.js')]),
 ('Shell/Search functional',['node',str(root/'shell_search_smoke.js')]),('FINAL hardening',['node',str(root/'final_hardening_smoke.js')]),
 ('Workspace mobile',['python3',str(root/'workspace_layout_smoke.py')]),('Creation mobile',['python3',str(root/'creation_layout_smoke.py')]),
 ('Finance mobile',['python3',str(root/'finance_layout_smoke.py')]),('Records/Quick mobile',['python3',str(root/'records_quick_layout_smoke.py')]),
 ('Analytics mobile',['python3',str(root/'analytics_layout_smoke.py')]),('Control/Quick mobile',['python3',str(root/'control_quick_layout_smoke.py')]),
 ('Shell/Search mobile',['python3',str(root/'shell_search_layout_smoke.py')]),('Daily Command mobile',['python3',str(root/'daily_command_layout_smoke.py')]),
 ('FINAL boot mobile',['python3',str(root/'final_boot_layout_smoke.py')]),('Native PDF RTL/pages',['python3',str(root/'pdf_native_smoke.py')])]
for label,cmd in smokes:
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=110)
    ok(label,r.returncode==0,(r.stdout+r.stderr).strip())

# PWA/assets
manifest=json.loads((root/'manifest.webmanifest').read_text());ok('Manifest valid',isinstance(manifest,dict))
for f,sz in [('icons/icon-192.png',(192,192)),('icons/icon-512.png',(512,512))]:
    im=Image.open(root/f);ok('PWA icon '+f,im.size==sz,str(im.size))
sw=(root/'service-worker.js').read_text()
ok('Service-worker hotfix cache version','moaqib-final-fix-01' in sw)
ok('SW Supabase bypass','if (isSupabase(url)) return;' in sw)
for needle in ['localStorage.clear(','eval(','document.write(']:
    count=sum((root/f).read_text().count(needle) for f in ['app.js','productivity.js','index.html'])
    ok('Dangerous primitive absent '+needle,count==0,f'count={count}')

# Typography + maintenance
css='\n'.join((root/f).read_text() for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
vals=[float(x) for x in re.findall(r'font-size:\s*([0-9.]+)px',css)]
ok('Typography floor >= 8.5px',bool(vals) and min(vals)>=8.5,f'min={min(vals) if vals else None}')
for f in ['LEGACY_CLEANUP_LOG.md','FULL_APP_AUDIT_2026-08-25.md','FINAL_RELEASE_NOTES.md']:
    ok('Maintenance '+f,(root/f).exists())

hash_files=['index.html','app.js','productivity.js','ui-foundation.css','productivity.css','ui-rebuild.css','service-worker.js','manifest.webmanifest']
hashes={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in hash_files}
(root/'final_fix01_audit_result.json').write_text(json.dumps({'passed':sum(x[1] for x in checks),'total':len(checks),'hashes':hashes},ensure_ascii=False,indent=2))
print('TOTAL_PASS',sum(x[1] for x in checks),'/',len(checks))
