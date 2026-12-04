"""Round-4 independent check of the 5 strongest claims among the next 30 pending strategies.
Strategy daily returns come from byte-identical copies of the author code (repo_copy/<id>_fresh, data fetched 2026-12-04);
RF, benchmarks, cost tiers, bootstrap, DSR, start-date and per-year checks are independent code on public Yahoo / Ken French data.
Adapted from ../quant_review3/repro/repro5.py (weekly engine option, vol-matched static mix, DSR at N=3140, start-date and per-year checks)."""
import json, pickle, math, sys, numpy as np, pandas as pd
from qstats import metrics, boot_sharpe_diff, boot_sharpe_ci, dsr, sharpe
BASE='/workspace/handover/quant_review4'
C=pd.read_csv('data/yahoo_adjclose.csv.gz',index_col=0,parse_dates=True); O=pd.read_csv('data/yahoo_adjopen.csv.gz',index_col=0,parse_dates=True)
ff=pd.read_csv('data/french_daily.csv',index_col=0,parse_dates=True)['RF']
bil=C['BIL'].pct_change()
rf=pd.concat([ff, bil[bil.index>ff.index[-1]]]).sort_index(); rf=rf[~rf.index.duplicated()]
SECT11='XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY'.split()
SPEC={
 '1130':dict(pool=['SPY','QQQ','GLD','SLV','USO'],split='2018-12-31',cdef=5,freq='W',invvol=True,ivlb=22),
 '651':dict(pool=SECT11,split='2024-12-31',cdef=5,freq='M',invvol=True,ivlb=125),
 '1107':dict(pool=['SPY','SHY'],split='2023-03-06',cdef=5,freq='W',invvol=False,volmatch=('SPY','SHY')),
 '924':dict(pool=['SPY','TLT','GLD','DBC','BIL'],split='2018-12-31',cdef=7,freq='M',invvol=True,ivlb=60),
 '841':dict(pool=['IXN','IXG','IXC','IXJ','RXI','EXI'],split='2019-12-31',cdef=10,freq='M',invvol=True,ivlb=60),
}
TIERS=[0,5,10,20,40]; NS=[68,540,1000,3140]
def first_days(idx,freq):
    s=pd.Series(idx,index=idx)
    g=[idx.year,idx.month] if freq=='M' else [idx.to_period('W-SUN')]
    return set(s.groupby(g).min().values)
def engine(cols,dates,weight_fn,cost_bps,freq='M'):
    """Weights decided with data to previous close, filled at the period's first trading-day open; cost per side on traded notional."""
    c=C.loc[:,cols].reindex(dates); o=O.loc[:,cols].reindex(dates)
    fd=first_days(dates,freq); cost=cost_bps/1e4; units=np.zeros(len(cols)); cash=1.0; prev=1.0; out=[]; tos=[]
    for i,d in enumerate(dates):
        to=0.0
        if d in fd or i==0:
            ov=o.loc[d].to_numpy(); val=units@ov+cash; w=weight_fn(d)
            tgt=val*w; cur=units*ov; traded=np.abs(tgt-cur).sum(); fee=traded*cost
            val2=val-fee; units=(val2*w)/ov; cash=val2-(units*ov).sum(); to=traded/val
        v=units@c.loc[d].to_numpy()+cash; out.append(v/prev-1); prev=v; tos.append(to)
    return pd.Series(out,index=dates), pd.Series(tos,index=dates)
def ew(pool): return lambda d: np.full(len(pool),1/len(pool))
def fixed(w): w=np.asarray(w,float); return lambda d: w
def invvol(pool,lb=60):
    r=C[pool].pct_change()
    def f(d):
        h=r.loc[:d].iloc[-lb-1:-1]; v=h.std().to_numpy(); w=1/np.maximum(v,1e-6); return w/w.sum()
    return f
def pick_series(caps,claim_full_sharpe,claim_bench_sharpe):
    full=max(len(c) for c in caps); cand=[c for c in caps if len(c)==full]
    def sh(c): r=c['return'].to_numpy(); return r.mean()/r.std(ddof=1)*math.sqrt(252)
    s=min(cand,key=lambda c:abs(sh(c)-claim_full_sharpe))
    b=min(cand,key=lambda c:abs(sh(c)-claim_bench_sharpe)) if claim_bench_sharpe is not None else None
    return s,(b if b is not None and abs(sh(b)-claim_bench_sharpe)<1e-6 else None),sh(s)
def load(id):
    res=json.loads(open(f'{BASE}/repo_copy/{id}_fresh/run_hooked.log').read().split('RESULTS_JSON: ')[-1])
    caps=pickle.load(open(f'{BASE}/repo_copy/{id}_fresh/caps.pkl','rb'))
    b=res['benchmark']; bsh=b.get('sharpe', (b.get('full') or {}).get('sharpe'))
    s,bauth,ssh=pick_series(caps,res['full']['sharpe'],bsh)
    r=s['return'].astype(float); r.index=pd.to_datetime(r.index); to=s['turnover'].astype(float); to.index=r.index
    if bauth is not None: bauth=bauth['return'].astype(float); bauth.index=r.index
    return res,r,to,bauth,ssh
def run(id):
    sp=SPEC[id]; pool=sp['pool']; fq=sp['freq']
    res,r,to,bauth,ssh=load(id)
    dates=r.index; rr=rf.reindex(dates).fillna(0.0)
    out=dict(id=id,pool=pool,freq=fq,start=str(dates[0].date()),end=str(dates[-1].date()),years=round(len(r)/252,2),author_sharpe_match=abs(ssh-res['full']['sharpe'])<1e-9,
             strategy_turnover_ann=round(float(to.mean()*252),2),default_cost_bps_per_side=sp['cdef'])
    TT=sorted(set(TIERS+[sp['cdef']]))
    tiers={t:r+to*(sp['cdef']-t)/1e4 for t in TT}
    bench={}
    for t in TT:
        bench[('EW',t)]=engine(pool,dates,ew(pool),t,fq)[0]
        if sp.get('invvol'): bench[('InvVol',t)]=engine(pool,dates,invvol(pool,sp['ivlb']),t,fq)[0]
    spy=C['SPY'].pct_change().reindex(dates); spy.iloc[0]=C['SPY'].reindex(dates).iloc[0]/O['SPY'].reindex(dates).iloc[0]-1-sp['cdef']/1e4
    d=sp['cdef']; S=tiers[d]; E=bench[('EW',d)]
    comps=[('strategy',S),('EW',E),('SPY',spy)]+([('InvVol',bench[('InvVol',d)])] if sp.get('invvol') else [])
    if sp.get('volmatch'):
        a,b=sp['volmatch']; tv=S.std(); best=None
        for w in np.arange(0.05,1.0001,0.01):
            x=engine([a,b],dates,fixed([w,1-w]),d,fq)[0]
            if best is None or abs(x.std()-tv)<best[0]: best=(abs(x.std()-tv),round(float(w),2),x)
        out['volmatched_static_weight']=best[1]; comps.append(('VolMatchedMix',best[2]))
    if bauth is not None: comps.append(('author_bench',bauth))
    tab=[]
    for t in TT:
        row=dict(cost_bps=t,strategy=metrics(tiers[t],rr)['sharpe_ex'],EW=metrics(bench[('EW',t)],rr)['sharpe_ex'])
        if sp.get('invvol'): row['InvVol']=metrics(bench[('InvVol',t)],rr)['sharpe_ex']
        row['strat_minus_EW']=round(row['strategy']-row['EW'],4); tab.append(row)
    out['cost_table_excess_sharpe']=tab
    out['full']={k:metrics(v,rr) for k,v in comps}
    if bauth is not None: out['author_bench_vs_my_EW_corr']=round(float(np.corrcoef(bauth,E)[0,1]),4)
    split=pd.Timestamp(sp['split'])
    for nm,mask in [('IS',dates<=split),('OOS',dates>split)]:
        out[nm]={k:metrics(v[mask],rr[mask])['sharpe_ex'] for k,v in comps}
    # per calendar year excess Sharpe difference vs EW and vs main comparator
    yrs={}
    for y in sorted(set(dates.year)):
        m=dates.year==y
        if m.sum()<120: continue
        yrs[int(y)]={k:metrics(v[m],rr[m])['sharpe_ex'] for k,v in comps}
    out['per_year']=yrs
    # start-date sensitivity: drop first 6 / 12 / 24 months
    sd={}
    for mo in [6,12,24]:
        st=dates[0]+pd.DateOffset(months=mo); m=dates>=st
        sd[f'drop_{mo}m']={k:metrics(v[m],rr[m])['sharpe_ex'] for k,v in comps}
    out['start_date_sensitivity']=sd
    out['boot_vs_EW']=boot_sharpe_diff(S,E,rr); out['boot_vs_SPY']=boot_sharpe_diff(S,spy,rr); out['boot_ci_strategy_excess']=boot_sharpe_ci(S,rr)
    if sp.get('invvol'): out['boot_vs_InvVol']=boot_sharpe_diff(S,bench[('InvVol',d)],rr)
    if sp.get('volmatch'): out['boot_vs_VolMatchedMix']=boot_sharpe_diff(S,dict(comps)['VolMatchedMix'],rr)
    if bauth is not None: out['boot_vs_author_bench']=boot_sharpe_diff(S,bauth,rr)
    ex=(S-rr); sk=float(((ex-ex.mean())**3).mean()/ex.std()**3); ku=float(((ex-ex.mean())**4).mean()/ex.std()**4)
    out['skew_kurt']=[round(sk,3),round(ku,3)]
    out['dsr']={str(N):dsr(sharpe(ex),len(ex)/252,N,sk,ku) for N in NS}
    # DSR of the excess-over-comparator return stream (active return), N=3140
    for k,v in comps[1:]:
        a=(S-v).dropna(); out.setdefault('dsr_active',{})[k]={str(N):dsr(sharpe(a),len(a)/252,N) for N in [68,3140]}
    json.dump(out,open(f'{BASE}/repro/results_{id}.json','w'),indent=1,default=str)
    print(json.dumps({k:out[k] for k in ['id','years','IS','OOS','boot_vs_EW','boot_vs_SPY','dsr','author_sharpe_match']},default=str)[:1800])
if __name__=='__main__':
    for id in sys.argv[1:]: run(id)
