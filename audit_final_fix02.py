from pathlib import Path
import re, subprocess, json, hashlib, tinycss2
root=Path(__file__).resolve().parent
base=Path('/mnt/data/MOAQIB_FINAL_FIX_01')
checks=[]
def ok(name,cond,detail=''):
    checks.append((name,bool(cond),detail)); print(('PASS' if cond else 'FAIL'),name,detail)
    if not cond: raise AssertionError(name+(' — '+detail if detail else ''))

def funcs(src):
    out={}
    for m in re.finditer(r'\b(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{',src):
        name=m.group(1); brace=src.find('{',m.start()); depth=0; quote=None; esc=False
        for i in range(brace,len(src)):
            c=src[i]
            if quote:
                if esc: esc=False
                elif c=='\\': esc=True
                elif c==quote: quote=None
                continue
            if c in "'\"`": quote=c
            elif c=='{': depth+=1
            elif c=='}':
                depth-=1
                if depth==0: out[name]=src[m.start():i+1]; break
    return out

for f in ['app.js','productivity.js','push-config.js','service-worker.js']:
    r=subprocess.run(['node','--check',str(root/f)],capture_output=True,text=True)
    ok('JS syntax '+f,r.returncode==0,(r.stderr or '').strip())
html=(root/'index.html').read_text(); app=(root/'app.js').read_text(); prod=(root/'productivity.js').read_text()
ids=re.findall(r'\bid=["\']([^"\']+)["\']',html)
ok('HTML IDs unique',len(ids)==len(set(ids)),f'{len(ids)}/{len(set(ids))}')
js='\n'.join((root/f).read_text() for f in ['app.js','productivity.js','push-config.js','service-worker.js'])
refs=set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)',js)); missing=sorted(refs-set(ids))
ok('DOM refs resolved',not missing,f'{len(refs)} refs; missing={missing}')
for f in ['ui-foundation.css','productivity.css','ui-rebuild.css']:
    rules=tinycss2.parse_stylesheet((root/f).read_text(),skip_whitespace=True,skip_comments=True)
    errs=[r for r in rules if getattr(r,'type',None)=='error']
    ok('CSS parse '+f,not errs,f'errors={len(errs)}')

# Exact requested fix 1: stall button keeps its component DOM and only content fields update.
for id_ in ['btn-toggle-stall','btn-toggle-stall-icon','btn-toggle-stall-title','btn-toggle-stall-subtitle']:
    ok('Stall control DOM '+id_,f'id="{id_}"' in html)
ok('No stall innerHTML overwrite','btnStall.innerHTML' not in app)
ok('Stall title textContent update','stallTitle.textContent' in app and 'stallSubtitle.textContent' in app and 'stallIcon.className' in app)
css=(root/'ui-rebuild.css').read_text()
ok('Stall typography protected','#btn-toggle-stall-title{font-size:9.5px!important' in css and '#btn-toggle-stall-subtitle{font-size:8.5px!important' in css)

# Exact requested fix 2: modest PDF typography enlargement, engine untouched.
for token in [
 'border-spacing:0;font-size:11.5px;border:1px solid #cfd5c7',
 'margin:8px 0 3px;font-size:26px;color:#2b3725',
 'border-spacing:0;font-size:12px;border:1px solid #d9ddcf;border-radius:14px;overflow:hidden;margin-bottom:14px',
 'font-size: 14px; text-align: right;',
]: ok('PDF typography token',token in app,token)
for token in ['id="pdf-title" style="color:#2b3725;font-size:29px','id="pdf-lawyer-name" style="font-weight:900;font-size:19px','id="pdf-tx-list" style="font-size:14px']:
    ok('PDF template typography',token in html,token)
# Rendering/pagination implementation byte-identical between fixes.
fb,fn=funcs((base/'app.js').read_text()),funcs(app)
changed=sorted(k for k in fb if k in fn and fb[k]!=fn[k])
ok('App function inventory preserved',set(fb)==set(fn),f'{len(fb)}/{len(fn)}')
ok('Only intended app functions changed',changed==sorted(['openTxDetails','exportFinancialReport','exportCurrentTransactionPDF','triggerPDF']),str(changed))
for name in ['preparePdfElement','pdfCloneWithCanvasImages','renderPdfElementNative','pdfSliceHasInk','exportPdfElement','getPaidAmount','getRemainingAmount','toggleStallTx','saveData','cloudSaveNow','cloudLoad','createNewTransaction','addTxPayment','addTxFollowUp','addTxNote','saveStation','reqDeleteTx']:
    ok('Core unchanged '+name,fb.get(name)==fn.get(name))
ok('Productivity byte-identical',(base/'productivity.js').read_bytes()==(root/'productivity.js').read_bytes())
ok('Foundation CSS byte-identical',(base/'ui-foundation.css').read_bytes()==(root/'ui-foundation.css').read_bytes())
ok('Productivity CSS byte-identical',(base/'productivity.css').read_bytes()==(root/'productivity.css').read_bytes())
ok('Manifest byte-identical',(base/'manifest.webmanifest').read_bytes()==(root/'manifest.webmanifest').read_bytes())
ok('Cache bumped for delivery','moaqib-final-fix-02' in (root/'service-worker.js').read_text())

smokes=[
('Transaction renderer',['node','transaction_renderer_smoke.js']),('Workspace renderer',['node','workspace_renderer_smoke.js']),('Creation flow',['node','creation_flow_smoke.js']),('Entity forms',['node','entity_forms_smoke.js']),('Finance functional',['node','finance_smoke.js']),('Records/Vault functional',['node','records_vault_smoke.js']),('Analytics functional',['node','analytics_smoke.js']),('Control/Quick functional',['node','control_quick_smoke.js']),('Shell/Search functional',['node','shell_search_smoke.js']),('FINAL hardening',['node','final_hardening_smoke.js']),('Workspace mobile',['python3','workspace_layout_smoke.py']),('Creation mobile',['python3','creation_layout_smoke.py']),('Finance mobile',['python3','finance_layout_smoke.py']),('Records/Quick mobile',['python3','records_quick_layout_smoke.py']),('Analytics mobile',['python3','analytics_layout_smoke.py']),('Control/Quick mobile',['python3','control_quick_layout_smoke.py']),('Shell/Search mobile',['python3','shell_search_layout_smoke.py']),('Daily Command mobile',['python3','daily_command_layout_smoke.py']),('FINAL boot mobile',['python3','final_boot_layout_smoke.py']),('Native PDF RTL/pages',['python3','pdf_native_smoke.py']),('PDF typography',['python3','pdf_typography_smoke.py']),('Stall control layout',['python3','tx_stall_layout_smoke.py'])]
for label,cmd in smokes:
    r=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=110)
    ok(label,r.returncode==0,(r.stdout+r.stderr).strip())

# Security primitives remain absent.
for needle in ['localStorage.clear(','eval(','document.write(']:
    count=sum((root/f).read_text().count(needle) for f in ['app.js','productivity.js','index.html'])
    ok('Dangerous primitive absent '+needle,count==0,f'count={count}')

hash_files=['index.html','app.js','productivity.js','ui-foundation.css','productivity.css','ui-rebuild.css','service-worker.js','manifest.webmanifest']
hashes={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in hash_files}
result={'passed':sum(x[1] for x in checks),'total':len(checks),'changed_functions':changed,'hashes':hashes}
(root/'final_fix02_audit_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('TOTAL_PASS',result['passed'],'/',result['total'])
