"""Compact brief for manual review of strategies/<id>_*.py (round 5)."""
import sys,re,json,glob
S='/workspace/quant_repo_staging/Quantative-Strategy/strategies'
M={x['id']:x for x in json.load(open('/workspace/handover/quant_review5/notes/all_197_metrics.json'))}
PAT={'neg_shift':r'shift\(\s*-\d','bfill':r'bfill|backfill','center':r'center\s*=\s*True','seed':r'seed\s*=|default_rng\(|random_state','today':r'datetime\.now|date\.today|Timestamp\.now','select':r'argmax|idxmax|max\(.*key|best_|select|choose|grid','sharpe_def':r'"sharpe":','rf':r'BIL|\^IRX|DGS3MO|DTB3|risk_free','shift':r'\.shift\(','fill':r'ffill|fillna'}
for i in sys.argv[1:]:
    f=glob.glob(f'{S}/{i}_*.py')[0]; t=open(f).read(); x=M[i]
    h=t.split('"""',2)[1]
    code=t.split('"""',2)[2]
    code=re.sub(r'(_[A-Z_]*(SNAPSHOT|DATA|B64|BLOB|PAYLOAD)[A-Z_]*\s*=\s*)("|b"|\(|\'\'\'|""").{2000,}?(\n\S)',lambda m:m.group(1)+'<blob>'+m.group(4),code,flags=re.S)
    print('#####',i,x['file'],x['status'],'| sx=%.3f bsx=%.3f lead=%+.3f raw=%.3f'%(x['sx'],x['bsx'],x['lead'],x['full']['sharpe']),'| IS sx',x['is'].get('sharpe_excess'),'OOS sx',x['oos'].get('sharpe_excess'),'| bench',x['bench_name'],'| bIS',x['bench_is'].get('sharpe_excess'),'bOOS',x['bench_oos'].get('sharpe_excess'))
    for k in ['author','sample','split','cost','lag','surv','params_txt','defects']: print(f'{k.upper()}:',x[k][:700])
    dm=re.search(r'Known defects[^:]*:\s*(.*)',h); print('DEFECTS2:',dm.group(1)[:600] if dm else '')
    for n,v in x['all_bench'].items(): print('BENCH:',n,{k:round(v[k],3) for k in ['sharpe','sharpe_excess','cagr','ann_vol'] if k in v})
    m=re.search(r'_?CONFIG(?:_YAML|_TEXT)?\s*=\s*(?:r|)"(.*?)"\n',t) or re.search(r'CONFIG\w*\s*=\s*\"\"\"(.*?)\"\"\"',t,re.S)
    if m: print('CFG:',m.group(1).encode().decode('unicode_escape','ignore')[:1300].replace('\n',' | '))
    else:
        m=re.search(r'(CONFIG|DEFAULT_CONFIG|PARAMS)\s*=\s*(\{.*?\n\})',code,re.S); print('CFG2:',re.sub(r'\s+',' ',m.group(2))[:900] if m else 'none')
    lines=code.splitlines()
    for k,v in PAT.items():
        hits=[(n+1,l.strip()[:110]) for n,l in enumerate(lines) if re.search(v,l) and len(l)<400]
        if hits: print(f' {k}({len(hits)}):',hits[:5])
    print(' defs:',' '.join(re.findall(r'^def (\w+)',code,re.M)))
    print()
