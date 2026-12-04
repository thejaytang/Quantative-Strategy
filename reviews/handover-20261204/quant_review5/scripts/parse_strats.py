"""Round 5: parse all 197 strategies/*.py headers (read-only). Status/flags from round-1 catalog."""
import re, json, sys
from pathlib import Path
sys.path.insert(0,'/workspace/handover/quant_review2/repro')
from parse_catalog import parse as parse_cat
STRAT=Path('/workspace/quant_repo_staging/Quantative-Strategy/strategies')
cat=parse_cat()
def kv(line):
    return {k:float(v) for k,v in re.findall(r'(\w+)=([-\d.eE+]+|nan)',line) if v!='nan'}
out=[]
for f in sorted(STRAT.glob('[0-9]*.py')):
    i=f.name.split('_')[0]; txt=f.read_text(encoding='utf8')
    h=txt.split('"""',2)[1] if txt.startswith('"""') else txt[:6000]
    r=dict(id=i,file=f.name,size=len(txt))
    c=cat.get(i,{}); r.update(status=c.get('status'),flags=c.get('flags'),cat_risk=c.get('risk'),start=c.get('start'),end=c.get('end'),oos_start=c.get('oos_start'))
    for part in ['is','oos','full']:
        m=re.search(r'\n\s+'+part+r': (.*)',h); r[part]=kv(m.group(1)) if m else {}
    bl=re.findall(r'\n\s+(benchmark[^\n:]*?)\s*(?:full)?: (cagr=.*)',h)
    bl=[(n,l) for n,l in bl if not re.search(r'\b(is|oos)\b',n.lower())]
    r['bench_name']=bl[0][0] if bl else ''; r['bench']=kv(bl[0][1]) if bl else {}
    r['all_bench']={n:kv(l) for n,l in bl}
    for part in ['is','oos']:
        m=re.search(r'\n\s+benchmark\s+'+part+r': (.*)',h); r['bench_'+part]=kv(m.group(1)) if m else {}
    for key,lab in [('cost','Costs and slippage'),('lag','Signal lag'),('surv','Survivorship bias'),('split','IS/OOS split'),('sample','Sample period'),('src','Data source'),('author','Author'),('params_txt','Parameter combinations tried'),('defects','Known defects')]:
        m=re.search(lab+r':\s*(.*)',h); r[key]=m.group(1).strip()[:1500] if m else ''
    m=re.search(r'Parameter combinations tried:\s*(\d+)',h); r['params']=int(m.group(1)) if m else None
    r['self_review']='self-review' in r['author'] or 'self-review' in h[:800]
    out.append(r)
json.dump(out,open('../notes/parsed_197.json','w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(out),Counter(x['status'] for x in out))
print('with full.sharpe_excess',sum(1 for x in out if 'sharpe_excess' in x['full']),'bench sx',sum(1 for x in out if 'sharpe_excess' in x['bench']),'bench any',sum(1 for x in out if x['bench']))
