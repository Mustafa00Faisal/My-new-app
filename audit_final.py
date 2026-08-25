from pathlib import Path
import re, json, subprocess, hashlib, zipfile
import tinycss2
from PIL import Image
root=Path(__file__).resolve().parent
base=Path('/mnt/data/MOAQIB_UIUX_REBUILD_11')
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
# 1 syntax/dom/css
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
json.loads((root/'manifest.webmanifest').read_text());ok('Manifest valid',True)
for f,sz in [('icons/icon-192.png',(192,192)),('icons/icon-512.png',(512,512))]:
    im=Image.open(root/f);ok('PWA icon '+f,im.size==sz,str(im.size))
# 2 final UI contracts / purge
runtime='\n'.join(strip_comments((root/f).read_text()) for f in ['index.html','app.js','productivity.js','ui-foundation.css','productivity.css','ui-rebuild.css'])
legacy=['view-section','input-field','animate-item','custom-option','translate-y-full','app-bg','v6-auth-','v6-control-','v6-entity-','v6-insights-','v6-records-','v6-finance-','v6-workspace-','v6-app-dock','v6-global-search']
hits=[x for x in legacy if x in runtime]
ok('Legacy presentation contracts absent',not hits,str(hits))
ok('Old presentation bundles absent',not (root/'styles.css').exists() and not (root/'tailwind-static.css').exists())
ok('FINAL UI generation marker','data-ui-generation="final"' in html)
ok('Boot screen present','id="mq-boot-screen"' in html and 'id="mq-boot-status"' in html)
ok('Boot CSS present','.mq-boot-screen{' in (root/'ui-foundation.css').read_text())
css='\n'.join((root/f).read_text() for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
vals=[float(x) for x in re.findall(r'font-size:\s*([0-9.]+)px',css)]
ok('Typography floor >= 8.5px',bool(vals) and min(vals)>=8.5,f'min={min(vals) if vals else None}')
# 3 regression suite
smokes=[
 ('Transaction renderer',['node',str(root/'transaction_renderer_smoke.js')]),('Workspace renderer',['node',str(root/'workspace_renderer_smoke.js')]),
 ('Creation flow',['node',str(root/'creation_flow_smoke.js')]),('Entity forms',['node',str(root/'entity_forms_smoke.js')]),
 ('Finance functional',['node',str(root/'finance_smoke.js')]),('Records/Vault functional',['node',str(root/'records_vault_smoke.js')]),
 ('Analytics functional',['node',str(root/'analytics_smoke.js')]),('Control/Quick functional',['node',str(root/'control_quick_smoke.js')]),
 ('Shell/Search functional',['node',str(root/'shell_search_smoke.js')]),('FINAL hardening',['node',str(root/'final_hardening_smoke.js')]),('FINAL boot mobile',['python3',str(root/'final_boot_layout_smoke.py')]),
 ('Workspace mobile',['python3',str(root/'workspace_layout_smoke.py')]),('Creation mobile',['python3',str(root/'creation_layout_smoke.py')]),
 ('Finance mobile',['python3',str(root/'finance_layout_smoke.py')]),('Records/Quick mobile',['python3',str(root/'records_quick_layout_smoke.py')]),
 ('Analytics mobile',['python3',str(root/'analytics_layout_smoke.py')]),('Control/Quick mobile',['python3',str(root/'control_quick_layout_smoke.py')]),
 ('Shell/Search mobile',['python3',str(root/'shell_search_layout_smoke.py')]),('Daily Command mobile',['python3',str(root/'daily_command_layout_smoke.py')])]
for label,cmd in smokes:
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=110)
    ok(label,r.returncode==0,(r.stdout+r.stderr).strip())
# 4 containment vs rebuild11
ba=(base/'app.js').read_text();ca=(root/'app.js').read_text();bp=(base/'productivity.js').read_text();cp=(root/'productivity.js').read_text()
bnames=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',ba));cnames=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',ca))
added=sorted(cnames-bnames);removed=sorted(bnames-cnames);changed=sorted(n for n in bnames&cnames if extract_named(ba,n)!=extract_named(ca,n))
ok('App FINAL change boundary',added==['finishBoot','setAuthButtonBusy','setBootStatus'] and not removed and changed==['init','initializeCloudSync','showSupabaseLogin','supabaseLogin','supabaseRegister'],f'added={added}; removed={removed}; changed={changed}')
bpn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',bp));cpn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',cp));pchanged=sorted(n for n in bpn&cpn if extract_named(bp,n)!=extract_named(cp,n))
ok('Productivity FINAL change boundary',bpn==cpn and pchanged==['loadScriptOnce'],f'changed={pchanged}')
critical=['normalizeDb','saveData','cloudSaveNow','cloudLoad','login','register','logout','supabaseLogout','createNewTransaction','getPaidAmount','getRemainingAmount','addTxPayment','addTxFollowUp','addTxNote','addStation','markTxStalled','completeTx','deleteTransaction','exportFinancialReport','triggerPDF','exportCurrentTransactionPDF','handleVaultUpload','exportData','importData','repairDatabase','renderAccounting','renderArchive','renderAnalyticsData','renderVault']
for n in critical:ok('Core unchanged '+n,extract_named(ba,n)==extract_named(ca,n))
# Auth semantics remain, UI busy state only on login/register.
for needle in ['signInWithPassword({ email, password })','signUp({ email, password })','await initializeCloudSync()']:
    ok('Auth semantic retained '+needle,needle in ca)
ok('Cloud blank-state recovery','showSupabaseLogin(\'تعذر الاتصال بالسحابة الآن.' in ca)
ok('PDF/Chart loader bounded retry','15000' in extract_named(cp,'loadScriptOnce') and "script.remove();" in extract_named(cp,'loadScriptOnce'))
# 5 PDF exact boundary vs rebuild11
oldhtml=(base/'index.html').read_text();ps='<!-- المساحة المخفية التي يتم فيها رسم قالب الـ PDF لتصديره لاحقاً -->';pe='<!-- بداية منطقة الأكواد البرمجية (JavaScript) -->'
ok('PDF template unchanged',oldhtml[oldhtml.index(ps):oldhtml.index(pe)]==html[html.index(ps):html.index(pe)])
for n in ['triggerPDF','exportCurrentTransactionPDF','exportFinancialReport','preparePdfElement','exportPdfElement']:
    ok('PDF function unchanged '+n,extract_named(ba,n)==extract_named(ca,n))
# 6 PWA/assets/security
sw=(root/'service-worker.js').read_text()
ok('FINAL service-worker cache version','moaqib-final-2026-08-25' in sw)
ok('SW Supabase bypass','if (isSupabase(url)) return;' in sw)
ok('SW app shell includes FINAL CSS',all(x in sw for x in ['./ui-foundation.css','./productivity.css','./ui-rebuild.css','./index.html']))
local=[]
for q in set(re.findall(r'(?:href=|src=)["\']([^"\']+)["\']',html)):
    if q.startswith(('http://','https://','data:','#')):continue
    q=q.split('?')[0].lstrip('./')
    if q and not q.endswith('/'):local.append(q)
miss=[q for q in sorted(set(local)) if not (root/q).exists()]
ok('Index local assets resolved',not miss,str(miss))
swrefs=set(re.findall(r"'\./([^']+)'",sw));miss=[q for q in sorted(swrefs) if q and not (root/q).exists()]
ok('Service-worker assets resolved',not miss,str(miss))
for needle in ['localStorage.clear(','eval(','document.write(']:
    count=sum((root/f).read_text().count(needle) for f in ['app.js','productivity.js','index.html'])
    ok('Dangerous primitive absent '+needle,count==0,f'count={count}')
# Cloud constants/schema protected
for n in ['normalizeDb','getPaidAmount','getRemainingAmount']:
    ok('Data contract protected '+n,extract_named(ba,n)==extract_named(ca,n))
# 7 maintenance files
for f in ['LEGACY_CLEANUP_LOG.md','FULL_APP_AUDIT_2026-08-25.md','FINAL_RELEASE_NOTES.md','FINAL_AUDIT.md']:
    ok('Maintenance '+f,(root/f).exists())
# hashes
hash_files=['index.html','app.js','productivity.js','ui-foundation.css','productivity.css','ui-rebuild.css','service-worker.js','manifest.webmanifest']
hashes={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in hash_files}
(root/'final_audit_result.json').write_text(json.dumps({'passed':sum(x[1] for x in checks),'total':len(checks),'hashes':hashes},ensure_ascii=False,indent=2))
print('TOTAL_PASS',sum(x[1] for x in checks),'/',len(checks))
