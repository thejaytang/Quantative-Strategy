"""Collect rerun results vs header claims for the 30 (round 5)."""
import json,re,glob,os
B='/workspace/handover/quant_review5'; S='/workspace/quant_repo_staging/Quantative-Strategy/strategies'
M={x['id']:x for x in json.load(open(f'{B}/notes/all_197_metrics.json'))}
top=json.load(open(f'{B}/top30.json')); out={}
def g(d,*ks):
    for k in ks:
        if not isinstance(d,dict): return None
        d=d.get(k)
    return d
for i in top:
    x=M[i]; r=dict(id=i)
    t=open(glob.glob(f'{S}/{i}_*.py')[0]).read()
    u=re.search(r'universe:\s*\[([^\]]*)\]',t.replace('\\n','\n')) or re.search(r'"universe":\s*\[([^\]]*)\]',t)
    r['universe']=[s.strip().strip('"\'') for s in u.group(1).split(',')] if u else None
    if not r['universe']:
        u=re.search(r'(?:UNIVERSE|TICKERS|ASSETS|SYMBOLS)\s*=\s*[\(\[]([^\)\]]*)[\)\]]',t); r['universe']=re.findall(r'["\']([A-Z^.\-]+)["\']',u.group(1)) if u else None
    lp=f'{B}/repo_copy/{i}/run_hooked.log'
    if os.path.exists(f'{B}/repo_copy/{i}_variant/run_hooked.log'): lp=f'{B}/repo_copy/{i}_variant/run_hooked.log'; r['variant']=True
    log=open(lp).read() if os.path.exists(lp) else ''
    js=re.findall(r'RESULTS_JSON:\s*(\{.*\})',log)
    r['rerun_ok']=bool(js)
    pc=re.findall(r'PARAM_COMBOS_TRIED:\s*(\d+)',log); r['param_combos_log']=int(pc[-1]) if pc else None
    r['header_params']=x['params']
    rob={}
    for l in log.splitlines():
        m=re.match(r'\s*([\w .%+\-/()=,]+?):\s*(\{"cagr".*\})\s*$',l)
        if m and not re.match(r'(IS|OOS|FULL|BENCHMARK)',m.group(1).upper()):
            try: rob[m.group(1).strip()]=json.loads(m.group(2)).get('sharpe_excess') or json.loads(m.group(2)).get('sharpe')
            except Exception: pass
    # table-form robustness (name then numbers)
    r['robust_is']=rob
    if js:
        j=json.loads(js[-1]); b=j.get('benchmark',{})
        r['bench_name']=b.get('name') or b.get('ticker') or b.get('symbol') or ''
        r['re_full_sx']=g(j,'full','sharpe_excess'); r['re_full_sr']=g(j,'full','sharpe')
        r['re_is_sx']=g(j,'is','sharpe_excess'); r['re_oos_sx']=g(j,'oos','sharpe_excess')
        r['b_full_sx']=g(b,'full','sharpe_excess') if 'full' in b else b.get('sharpe_excess')
        r['b_is_sx']=g(b,'is','sharpe_excess'); r['b_oos_sx']=g(b,'oos','sharpe_excess')
        r['vol']=g(j,'full','ann_vol'); r['b_vol']=g(b,'full','ann_vol') if 'full' in b else b.get('ann_vol')
        r['turnover']=g(j,'full','turnover'); r['data_range']=j.get('data_range')
        hs=x['full'].get('sharpe'); r['header_vs_rerun_sharpe_diff']=None if hs is None or r['re_full_sr'] is None else abs(hs-r['re_full_sr'])
    r['header_sx']=x['sx']; r['header_bsx']=x['bsx']; r['header_lead']=x['lead']; r['start']=x['start']; r['end']=x['end']
    r['is_lead']=None if r.get('re_is_sx') is None or r.get('b_is_sx') is None else r['re_is_sx']-r['b_is_sx']
    r['oos_lead']=None if r.get('re_oos_sx') is None or r.get('b_oos_sx') is None else r['re_oos_sx']-r['b_oos_sx']
    r['default_is_best']=(max(rob.values())<=r['re_is_sx']+1e-12) if rob and r.get('re_is_sx') is not None and all(isinstance(v,(int,float)) for v in rob.values()) else None
    out[i]=r
json.dump(out,open(f'{B}/notes/rerun_30.json','w'),indent=1,ensure_ascii=False)
f=lambda v:'  NA ' if v is None else f'{v:+.3f}'
for i,r in out.items():
    print(i,'ok' if r['rerun_ok'] else 'NORUN','d=%s'%('NA' if r.get('header_vs_rerun_sharpe_diff') is None else '%.1e'%r['header_vs_rerun_sharpe_diff']),'lead',f(r['header_lead']),'IS',f(r['is_lead']),'OOS',f(r['oos_lead']),'vol %s/%s'%(r.get('vol') and round(r['vol'],3),r.get('b_vol') and round(r['b_vol'],3)),'TO',r.get('turnover') and round(r['turnover'],2),'P',r['header_params'],r['param_combos_log'],'best?',r['default_is_best'],'|',str(r.get('bench_name'))[:40],'|',','.join(r['universe'] or [])[:70])
