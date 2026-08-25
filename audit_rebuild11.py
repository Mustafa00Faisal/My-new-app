from pathlib import Path
import re, json, subprocess, hashlib, tinycss2
from PIL import Image
root=Path(__file__).resolve().parent
base=Path('/mnt/data/rebuild11/MOAQIB_UIUX_REBUILD_10')
checks=[]
def ok(name,cond,detail=''):
    checks.append((name,bool(cond),detail))
    print(('PASS' if cond else 'FAIL'),name,detail)
    if not cond: raise AssertionError(name+(' — '+detail if detail else ''))

def strip_comments(s):
    s=re.sub(r'/\*.*?\*/','',s,flags=re.S)
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    return s

def extract_named(src,name):
    m=re.search(r'\bfunction\s+'+re.escape(name)+r'\s*\([^)]*\)\s*\{',src)
    if not m:return None
    brace=src.find('{',m.start()); depth=0; quote=None; esc=False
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

def normalize_presentation_contracts(s):
    if s is None:return None
    return (s.replace('custom-option mq-picker-option','mq-picker-option')
             .replace('view-section','mq-view')
             .replace('input-field','mq-field')
             .replace('animate-item','mq-enter')
             .replace('translate-y-full','is-closed'))

# 1) Syntax / DOM / CSS / JSON
for f in ['app.js','productivity.js','push-config.js','service-worker.js']:
    r=subprocess.run(['node','--check',str(root/f)],capture_output=True,text=True)
    ok('JS syntax '+f,r.returncode==0,(r.stderr or '').strip())
html=(root/'index.html').read_text(encoding='utf-8')
ids=re.findall(r'\bid=["\']([^"\']+)["\']',html)
ok('HTML IDs unique',len(ids)==len(set(ids)),f'{len(ids)}/{len(set(ids))}')
js='\n'.join((root/f).read_text(encoding='utf-8') for f in ['app.js','productivity.js','push-config.js','service-worker.js'])
refs=set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)',js)); missing=sorted(refs-set(ids))
ok('DOM refs resolved',not missing,f'{len(refs)} refs; missing={missing}')
attrs=re.findall(r'\bon(?:click|input|change|submit|keydown|keyup|focus|blur)=["\']([^"\']+)["\']',html)
fn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',js)); fn.update(re.findall(r'window\.([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\(?[^=\n]*=>)',js))
targets=[]
for a in attrs: targets += re.findall(r'\b([A-Za-z_$][\w$]*)\s*\(',a)
ignore={'if','setTimeout','setInterval','String','Number','Boolean','Date','parseInt','parseFloat','confirm','alert','event','getElementById','click','focus'}
unresolved=sorted(set(targets)-fn-ignore)
ok('Inline handlers resolved',not unresolved,f'{len(attrs)} handlers; unresolved={unresolved}')
for f in ['ui-foundation.css','productivity.css','ui-rebuild.css']:
    rules=tinycss2.parse_stylesheet((root/f).read_text(encoding='utf-8'),skip_whitespace=True,skip_comments=True)
    errs=[r for r in rules if getattr(r,'type',None)=='error']
    ok('CSS parse '+f,not errs,f'errors={len(errs)}')
json.loads((root/'manifest.webmanifest').read_text(encoding='utf-8')); ok('Manifest valid',True)
for f,sz in [('icons/icon-192.png',(192,192)),('icons/icon-512.png',(512,512))]:
    im=Image.open(root/f); ok('PWA icon '+f,im.size==sz,str(im.size))

# 2) True legacy purge
ok('Legacy styles.css physically removed',not (root/'styles.css').exists())
ok('Tailwind static bundle physically removed',not (root/'tailwind-static.css').exists())
links=' '.join(re.findall(r'(?:href|src)=["\']([^"\']+)["\']',html))
ok('Index does not reference removed CSS','styles.css' not in links and 'tailwind-static.css' not in links,links)
runtime_no_comments='\n'.join(strip_comments((root/f).read_text(encoding='utf-8')) for f in ['index.html','app.js','productivity.js','ui-foundation.css','productivity.css','ui-rebuild.css'])
legacy_tokens=['view-section','input-field','animate-item','custom-option','translate-y-full','app-bg','card-gradient','glass-panel','hover-lift','tx-details-','v6-auth-','v6-control-','v6-entity-','v6-insights-','v6-records-','v6-finance-','v6-workspace-','v6-app-dock','v6-global-search','bottom-nav','nav-item']
hits=[x for x in legacy_tokens if x in runtime_no_comments]
ok('Legacy presentation contracts absent',not hits,str(hits))
css_runtime='\n'.join((root/f).read_text(encoding='utf-8') for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
ok('No .v6 CSS selectors','.v6-' not in strip_comments(css_runtime))
old_colors=['#4f46e5','#9333ea','#6366f1','#818cf8','#5b55e8','#7c3aed','rgba(91,85,232','rgba(79,70,229','rgba(99,102,241']
color_hits=[c for c in old_colors if c.lower() in css_runtime.lower()]
ok('Old purple palette absent',not color_hits,str(color_hits))
visible_old=['MOAQIB · V6 CORE','V6 FINAL','نفس محرك V6 المدقق','واجهة موحدة · وظائف V6 الأصلية محفوظة','محتوى قاعدة V6 الحالية']
old_text_hits=[x for x in visible_old if x in html]
ok('Old version branding removed from visible UI',not old_text_hits,str(old_text_hits))
# Class vocabulary in static HTML should be mq/fa/semantic-state only.
classes=[]
for m in re.finditer(r'class=["\']([^"\']+)["\']',html): classes += m.group(1).split()
allowed=lambda c:(c.startswith('mq-') or c.startswith('fa-') or c in {'fa-solid','fa-regular','hidden','active','selected','light'} or c.startswith('is-'))
bad=sorted(set(c for c in classes if not allowed(c)))
ok('Static class vocabulary clean',not bad,str(bad))
# Global typography floor.
vals=[float(x) for x in re.findall(r'font-size:\s*([0-9.]+)px',css_runtime)]
ok('Global mq typography >= 8.5px',bool(vals) and min(vals)>=8.5,f'min={min(vals) if vals else None}')

# 3) Design-system contracts
required=['mq-shell','mq-view','mq-screen','mq-field','mq-enter','mq-auth-gate','mq-dock','mq-nav-overlay','mq-search-overlay','mq-case-workspace','mq-create-screen','mq-finance-screen','mq-records-screen','mq-analytics-view','mq-control-screen','mq-launch-overlay','mq-productivity-sheet']
miss=[x for x in required if x not in runtime_no_comments]
ok('Unified mq design contracts present',not miss,str(miss))
ok('REBUILD 11 data generation marker','data-ui-generation="rebuild-11"' in html)
ok('Daily desk full-screen mobile contract','@media(max-width:700px)' in (root/'productivity.css').read_text(encoding='utf8') and 'height:100dvh' in (root/'productivity.css').read_text(encoding='utf8'))
ok('Daily cards cannot grid-collapse','min-height:112px' in (root/'productivity.css').read_text(encoding='utf8'))

# 4) Functional + mobile regression suite
smokes=[
 ('Transaction renderer',['node',str(root/'transaction_renderer_smoke.js')]),
 ('Workspace renderer',['node',str(root/'workspace_renderer_smoke.js')]),
 ('Creation flow',['node',str(root/'creation_flow_smoke.js')]),
 ('Entity forms',['node',str(root/'entity_forms_smoke.js')]),
 ('Finance functional',['node',str(root/'finance_smoke.js')]),
 ('Records/Vault functional',['node',str(root/'records_vault_smoke.js')]),
 ('Analytics functional',['node',str(root/'analytics_smoke.js')]),
 ('Control/Quick functional',['node',str(root/'control_quick_smoke.js')]),
 ('Shell/Search functional',['node',str(root/'shell_search_smoke.js')]),
 ('Workspace mobile',['python3',str(root/'workspace_layout_smoke.py')]),
 ('Creation mobile',['python3',str(root/'creation_layout_smoke.py')]),
 ('Finance mobile',['python3',str(root/'finance_layout_smoke.py')]),
 ('Records/Quick mobile',['python3',str(root/'records_quick_layout_smoke.py')]),
 ('Analytics mobile',['python3',str(root/'analytics_layout_smoke.py')]),
 ('Control/Quick mobile',['python3',str(root/'control_quick_layout_smoke.py')]),
 ('Shell/Search mobile',['python3',str(root/'shell_search_layout_smoke.py')]),
 ('Daily Command mobile',['python3',str(root/'daily_command_layout_smoke.py')]),
]
for label,cmd in smokes:
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=110)
    ok(label,r.returncode==0,(r.stdout+r.stderr).strip())

# 5) Function-by-function containment vs audited REBUILD 10
ba=(base/'app.js').read_text(encoding='utf-8'); ca=(root/'app.js').read_text(encoding='utf-8')
bnames=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',ba)); cnames=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',ca))
ok('App function inventory stable',bnames==cnames,f'{len(cnames)} functions')
raw_changed=[n for n in sorted(bnames) if extract_named(ba,n)!=extract_named(ca,n)]
sem_changed=[n for n in sorted(bnames) if normalize_presentation_contracts(extract_named(ba,n))!=extract_named(ca,n)]
ok('App changes are presentation-contract renames only',not sem_changed,f'raw={raw_changed}; semantic={sem_changed}')
bp=(base/'productivity.js').read_text(encoding='utf-8'); cp=(root/'productivity.js').read_text(encoding='utf-8')
bpn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',bp)); cpn=set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(',cp))
ok('Productivity function inventory stable',bpn==cpn,f'{len(cpn)} functions')
psem=[n for n in sorted(bpn) if normalize_presentation_contracts(extract_named(bp,n))!=extract_named(cp,n)]
ok('Productivity logic unchanged after contract rename',not psem,str(psem))
critical=['normalizeDb','saveData','cloudSaveNow','cloudLoad','login','register','logout','supabaseLogin','supabaseRegister','supabaseLogout','createNewTransaction','getPaidAmount','getRemainingAmount','addTxPayment','addTxFollowUp','addTxNote','addStation','markTxStalled','completeTx','deleteTransaction','exportFinancialReport','triggerPDF','exportCurrentTransactionPDF','handleVaultUpload','exportData','importData','repairDatabase']
for n in critical:
    ok('Critical logic unchanged '+n,extract_named(ba,n)==extract_named(ca,n))

# 6) PDF boundary unchanged
oldhtml=(base/'index.html').read_text(encoding='utf-8'); ps='<!-- المساحة المخفية التي يتم فيها رسم قالب الـ PDF لتصديره لاحقاً -->'; pe='<!-- بداية منطقة الأكواد البرمجية (JavaScript) -->'
ok('PDF template unchanged',oldhtml[oldhtml.index(ps):oldhtml.index(pe)]==html[html.index(ps):html.index(pe)])
for n in ['triggerPDF','exportCurrentTransactionPDF','exportFinancialReport']:
    ok('PDF function unchanged '+n,extract_named(ba,n)==extract_named(ca,n))
ok('PDF wrapper migrated to foundation','#pdf-export-wrapper{' in (root/'ui-foundation.css').read_text(encoding='utf8'))

# 7) PWA / assets / safety
sw=(root/'service-worker.js').read_text(encoding='utf-8')
ok('Service Worker version 11','moaqib-uiux-rebuild-11' in sw)
ok('SW caches new foundation','./ui-foundation.css' in sw)
ok('SW caches index shell','./index.html' in sw)
ok('SW no deleted CSS refs','styles.css' not in sw and 'tailwind-static.css' not in sw)
ok('SW bypasses Supabase','if (isSupabase(url)) return;' in sw)
refs_local=set(re.findall(r'(?:href=|src=)["\']([^"\']+)["\']',html)); local=[]
for q in refs_local:
    if q.startswith(('http://','https://','data:','#')):continue
    q=q.split('?')[0].lstrip('./')
    if q and not q.endswith('/'):local.append(q)
miss=[q for q in sorted(set(local)) if not (root/q).exists()]
ok('Index local assets resolved',not miss,str(miss))
swrefs=set(re.findall(r"'\./([^']+)'",sw)); miss=[q for q in sorted(swrefs) if q and not (root/q).exists()]
ok('Service Worker local assets resolved',not miss,str(miss))
for needle in ['localStorage.clear(','eval(','document.write(']:
    count=sum((root/f).read_text(encoding='utf-8').count(needle) for f in ['app.js','productivity.js','index.html'])
    ok('Dangerous primitive absent '+needle,count==0,f'count={count}')

# 8) Runtime footprint improvement
old_runtime=sum((base/f).stat().st_size for f in ['styles.css','tailwind-static.css','ui-foundation.css','productivity.css','ui-rebuild.css'])
new_runtime=sum((root/f).stat().st_size for f in ['ui-foundation.css','productivity.css','ui-rebuild.css'])
ok('Presentation runtime footprint reduced',new_runtime<old_runtime,f'{old_runtime} -> {new_runtime} bytes ({old_runtime-new_runtime} removed)')

# Maintenance docs are written before final rerun.
for f in ['LEGACY_CLEANUP_LOG.md','FULL_APP_AUDIT_2026-08-25.md','REBUILD_11_NOTES.md','AUDIT_REBUILD_11.md']:
    ok('Maintenance history '+f,(root/f).exists())

hash_files=['index.html','app.js','ui-foundation.css','ui-rebuild.css','productivity.css','productivity.js','service-worker.js']
hashes={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in hash_files}
result={'pass':len(checks),'total':len(checks),'ids':len(ids),'dom_refs':len(refs),'handlers':len(attrs),'app_raw_changed':raw_changed,'app_semantic_changed':sem_changed,'runtime_css_before':old_runtime,'runtime_css_after':new_runtime,'hashes':hashes}
(root/'audit11_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('TOTAL_PASS',len(checks))
