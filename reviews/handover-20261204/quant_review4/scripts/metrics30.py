import json,re,os,datetime as dt
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
top=json.load(open('top30.json')); rows={r['dir']:r for r in json.load(open('pending_parsed.json'))}
def years(rng):
    s=json.dumps(rng); d=re.findall(r'(\d{4}-\d\d-\d\d)',s)
    if 'start' in s and isinstance(rng,dict):
        a=rng.get('start') or rng.get('backtest_start'); b=rng.get('end')
        if a and b: d=[a,b]
    a=dt.date.fromisoformat(d[0]); b=dt.date.fromisoformat(d[-1]); return a.isoformat(),b.isoformat(),(b-a).days/365.25
def bget(b,part,key):
    if part in b and isinstance(b[part],dict): return b[part].get(key)
    return b.get(key) if part=='full' else None
out=[]
for d in top:
    res=rows[d]['res']; b=res['benchmark']; bt=open(f'{R}/{d}/backtest_results.md').read()
    a,e,y=years(res['data_range'])
    # robustness IS sharpe values
    rob=[]
    for l in bt.split('\n'):
        if re.search(r'(?i)robust|lookback|window|cost|friction|radius|=|_x2|confidence|tail|iid|half_life|horizon',l) and '"sharpe"' in l and 'RESULTS_JSON' not in l and not re.match(r'\s*(IS|OOS|FULL)\b',l):
            m=re.search(r'"sharpe":\s*([-\d.e]+)',l); rob.append(float(m.group(1)))
    r=dict(dir=d,start=a,end=e,years=round(y,1),
      sr=res['full']['sharpe'],sx=res['full']['sharpe_excess'],vol=res['full']['ann_vol'],cagr=res['full']['cagr'],mdd=res['full']['max_drawdown'],to=res['full'].get('turnover'),
      is_sr=res['is']['sharpe'],is_sx=res['is'].get('sharpe_excess'),oos_sr=res['oos']['sharpe'],oos_sx=res['oos'].get('sharpe_excess'),
      b_sr=bget(b,'full','sharpe'),b_sx=bget(b,'full','sharpe_excess'),b_cagr=bget(b,'full','cagr'),b_is_sx=bget(b,'is','sharpe_excess'),b_oos_sx=bget(b,'oos','sharpe_excess'),
      bname=str(b.get('name') or b.get('ticker') or b.get('symbol') or b.get('tickers') or ''),
      rob_is=rob,params=rows[d]['params'])
    r['raw_minus_ex']=r['sr']-r['sx']; r['lead_x']=None if r['b_sx'] is None else r['sx']-r['b_sx']
    r['oos_lead_x']=None if (r['b_oos_sx'] is None or r['oos_sx'] is None) else r['oos_sx']-r['b_oos_sx']
    r['default_is_best']= bool(rob) and r['is_sr']>=max(rob)-1e-9
    out.append(r)
json.dump(out,open('metrics_top30.json','w'),indent=1)
f=lambda v:'  NA ' if v is None else f'{v:6.3f}'
print('dir                 yrs  SR   SRx   bSRx  lead  ISx   OOSx  bOOSx oLead  raw-ex vol  TO  best? robIS')
for r in out: print(f"{r['dir'][:18]:18} {r['years']:4} {f(r['sr'])}{f(r['sx'])}{f(r['b_sx'])}{f(r['lead_x'])}{f(r['is_sx'])}{f(r['oos_sx'])}{f(r['b_oos_sx'])}{f(r['oos_lead_x'])}{f(r['raw_minus_ex'])}{f(r['vol'])}{f(r['to'])} {r['default_is_best']} {[round(x,2) for x in r['rob_is']]} {r['bname'][:25]}")
