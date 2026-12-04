import os,re,json,glob,yaml
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
cat=open('/workspace/handover/quant_review/catalog_all_197.md').read()
cat_ids=set(re.findall(r'^\| (\d+) \|',cat,re.M))
rows=[]
for d in sorted(os.listdir(R)):
    p=os.path.join(R,d); r={'dir':d,'id':d.split('_')[0]}
    bt=os.path.join(p,'backtest_results.md')
    txt=open(bt).read() if os.path.exists(bt) else ''
    m=re.findall(r'RESULTS_JSON:\s*(\{.*\})',txt)
    r['in_catalog']=r['id'] in cat_ids
    if m:
        try:
            j=json.loads(m[-1]); r['res']=j
        except Exception as e: r['err']=str(e)
    else: r['err']='no RESULTS_JSON'
    pc=re.findall(r'PARAM_COMBOS_TRIED:\s*(\d+)',txt); r['params']=int(pc[-1]) if pc else None
    r['status']=re.findall(r'状态：(\S+)',txt)[:1]
    try: r['cfg']=yaml.safe_load(open(os.path.join(p,'config.yaml')))
    except Exception as e: r['cfg']=None
    rows.append(r)
json.dump(rows,open('pending_parsed.json','w'),default=str,indent=0)
ok=[r for r in rows if 'res' in r]
print(len(rows),len(ok),sum(r['in_catalog'] for r in rows))
from collections import Counter
print(Counter(r.get('err') for r in rows if 'err' in r))
print(Counter(tuple(sorted(r['res'].keys())) for r in ok).most_common(8))
