import json,re,os,hashlib,filecmp
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'; I='<LOCAL_STRATEGIES_DIR>'
top=json.load(open('top30.json')); summ={o['dir']:o for o in json.load(open('pending_summary.json'))}
PAT={'neg_shift':r'shift\(\s*-\d','bfill':r'bfill|backfill|method=.b','center':r'center\s*=\s*True','future_idx':r'\[\s*t\s*\+\s*1\s*\]|iloc\[\s*i\s*\+\s*1','seed':r'seed','sharpe_def':r'def\s+\w*(sharpe|metrics|perf|stats)\w*','rf':r'\^IRX|BIL|DFF|DGS3MO|TB3MS|risk_free|rf_','scale':r'\.fit\(|StandardScaler|fit_transform','shuffle':r'shuffle|train_test_split|KFold','dropna_all':r'dropna\(\s*\)','today':r'datetime\.now|date\.today|Timestamp\.now|today\(\)'}
res={}
for d in top:
    p=f'{R}/{d}'; s=open(f'{p}/strategy.py').read(); bt=open(f'{p}/backtest_results.md').read(); rd=open(f'{p}/README.md').read()
    cfg=open(f'{p}/config.yaml').read()
    r={'dir':d}
    for k,v in PAT.items():
        r[k]=[ (i+1,l.strip()[:120]) for i,l in enumerate(s.splitlines()) if re.search(v,l)][:6]
    m=re.search(r'日志路径：(\S+)',bt); sha=re.search(r'日志 sha256：(\w+)',bt)
    lp=m.group(1) if m else None
    r['log_exists']=bool(lp and os.path.exists(lp))
    if r['log_exists']:
        h=hashlib.sha256(open(lp,'rb').read()).hexdigest(); r['log_sha_ok']=(sha and h==sha.group(1))
        lt=open(lp).read(); a=re.findall(r'RESULTS_JSON:\s*(\{.*\})',lt); b=re.findall(r'RESULTS_JSON:\s*(\{.*\})',bt)
        r['json_match']= bool(a and b and json.loads(a[-1])==json.loads(b[-1]))
    ip=f'{I}/{d}/strategy.py'; r['code_same_as_invsys']=filecmp.cmp(ip,f'{p}/strategy.py',shallow=False) if os.path.exists(ip) else None
    r['arxiv']=re.findall(r'arxiv\.org/abs/(\d{4})\.\d+',rd)[:1]
    r['paper_year']=re.findall(r'，((?:19|20)\d\d)。',rd)[:1]
    r['self_review']='REVIEW_codex_self.md' in os.listdir(p)
    r['reviewer_line']=re.findall(r'审查：([^\n]*)',bt)[:1]
    r['cost']=re.findall(r'(?:cost|slippage|fee|commission|bps)\w*\s*:\s*[\d.]+',cfg)
    r['robust']=re.findall(r'label:\s*(\S+)',cfg)
    r['defects']=rd.split('已知缺陷')[-1][:1500] if '已知缺陷' in rd else ''
    r['params']=summ[d]['params']
    res[d]=r
json.dump(res,open('mech_top30.json','w'),ensure_ascii=False,indent=1)
for d,r in res.items(): print(d[:40],r['log_exists'],r.get('log_sha_ok'),r.get('json_match'),r['code_same_as_invsys'],r['arxiv'],r['paper_year'],'neg',len(r['neg_shift']),'bf',len(r['bfill']),'ctr',len(r['center']),r['cost'][:3],r['robust'])
