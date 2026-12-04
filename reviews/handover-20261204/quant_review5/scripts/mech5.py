"""Mechanical checks for the 30 (round 5): look-ahead patterns, paper id/year, robustness variants from the rerun log, declared vs logged params."""
import json,re,glob
S='/workspace/quant_repo_staging/Quantative-Strategy/strategies'; B='/workspace/handover/quant_review5'
RR=json.load(open(f'{B}/notes/rerun_30.json'))
PAT={'neg_shift':r'shift\(\s*-\s*\d','bfill':r'bfill|backfill|fillna\(method=.b','center':r'center\s*=\s*True','future_iloc':r'iloc\[\s*\w+\s*\+\s*1\s*\]','today':r'datetime\.now|date\.today|Timestamp\.now'}
out={}
for i,r in RR.items():
    f=glob.glob(f'{S}/{i}_*.py')[0]; t=open(f).read(); code=t.split('# === CODE START')[-1]
    o={k:[(n+1,l.strip()[:100]) for n,l in enumerate(code.splitlines()) if len(l)<400 and re.search(v,l)] for k,v in PAT.items()}
    a=re.findall(r'arxiv\.org/abs/(\d{4})\.(\d+)',t); o['arxiv']=f'{a[0][0]}.{a[0][1]}' if a else None
    o['paper_yymm']=a[0][0] if a else None
    py=re.findall(r'Paper:[^\n]*?\b((?:19|20)\d\d)\b',t); o['paper_year_txt']=py[:1]
    o['robust_is']=r['robust_is']; o['re_is_sx']=r.get('re_is_sx'); o['header_params']=r['header_params']; o['log_params']=r['param_combos_log']
    out[i]=o
    print(i,o['arxiv'],o['paper_year_txt'],'neg',len(o['neg_shift']),'bf',len(o['bfill']),'ctr',len(o['center']),'iloc+1',len(o['future_iloc']),'P',o['header_params'],o['log_params'],'IS',None if o['re_is_sx'] is None else round(o['re_is_sx'],3),{k[:22]:round(v,3) for k,v in o['robust_is'].items() if isinstance(v,(int,float))})
json.dump(out,open(f'{B}/notes/mech_30.json','w'),indent=1,ensure_ascii=False)
