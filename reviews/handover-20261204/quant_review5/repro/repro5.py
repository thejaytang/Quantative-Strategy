"""Round-5 independent check of the 5 strongest claims among 30 not-yet-reviewed strategies/ files.
Strategy daily returns: byte-identical copies of the author file (repo_copy/<id>/), run 2026-12-04 by run_hooked5.py (metrics() input captured, logic untouched).
Independent code (this file + qstats.py): RF (Ken French daily, BIL after its last date), same-pool EW engine, inverse-vol, vol-matched static mix,
SPY buy&hold, cost tiers, circular block bootstrap (21d, 4000), DSR N=68/540/1000/3140, IS/OOS, per-year, start-date checks.
Adapted from ../../quant_review4/repro/repro4.py (added quarterly/daily engine frequency)."""
import json, pickle, math, sys, glob, numpy as np, pandas as pd
from qstats import metrics, boot_sharpe_diff, boot_sharpe_ci, dsr, sharpe
BASE='/workspace/handover/quant_review5'
C=pd.read_csv('data/yahoo_adjclose.csv.gz',index_col=0,parse_dates=True); O=pd.read_csv('data/yahoo_adjopen.csv.gz',index_col=0,parse_dates=True)
ff=pd.read_csv('data/french_daily.csv',index_col=0,parse_dates=True)['RF']
bil=C['BIL'].pct_change()
rf=pd.concat([ff, bil[bil.index>ff.index[-1]]]).sort_index(); rf=rf[~rf.index.duplicated()]
SPEC={
 '587':dict(pool=['SPY','TLT','GLD','VNQ'],split='2018-12-31',cdef=10,freq='M',invvol=True,ivlb=63),
 '811':dict(pool=['VTI','IWM','AGG','LQD','MUB','DBC','GLD'],split='2016-12-31',cdef=10,freq='M',invvol=True,ivlb=252),
 '623':dict(pool=['SPY','EFA','TLT','GLD','DBC','VNQ'],split='2018-12-31',cdef=8,freq='M',invvol=True,ivlb=63),
 '589':dict(pool=['SPY','QQQ','DIA','MDY','GLD','SLV','USO','DBC'],split='2021-12-31',cdef=7,freq='M',invvol=True,ivlb=63),
 '585':dict(pool=['SPY','QQQ','IWM','EFA','IEF','TLT','GLD'],split='2016-12-31',cdef=10,freq='Q',invvol=True,ivlb=252),
}
TIERS=[0,5,10,20,40]; NS=[68,540,1000,3140]
def first_days(idx,freq):
    s=pd.Series(idx,index=idx)
    if freq=='D': return set(idx)
    g={'M':[idx.year,idx.month],'Q':[idx.year,idx.quarter],'W':[idx.to_period('W-SUN')]}[freq]
    return set(s.groupby(g).min().values)
def engine(cols,dates,weight_fn,cost_bps,freq='M'):
    """Weights from data to previous close, filled at the period's first trading-day open; cost per side on traded notional."""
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
def load(id):
    lp=[p for p in sorted(glob.glob(f'{BASE}/repo_copy/{id}/run_hooked.log')+glob.glob(f'{BASE}/repo_copy/{id}_variant/run_hooked.log')) if 'RESULTS_JSON' in open(p).read()][0]
    log=open(lp).read(); wd=lp.rsplit('/',1)[0]
    res=json.loads(log.split('RESULTS_JSON: ')[-1].strip().split('\n')[0])
    caps=pickle.load(open(f'{wd}/caps.pkl','rb'))
    caps=[a for n,a,b in caps if hasattr(a,'columns') and 'return' in a.columns]
    full=max(len(c) for c in caps); cand=[c for c in caps if len(c)==full]
    def sh(c): r=c['return'].to_numpy(float); return r.mean()/r.std(ddof=1)*math.sqrt(252)
    s=min(cand,key=lambda c:abs(sh(c)-res['full']['sharpe']))
    b=res.get('benchmark',{}); bsh=(b.get('full') or {}).get('sharpe', b.get('sharpe'))
    bauth=None
    if bsh is not None:
        bb=min(cand,key=lambda c:abs(sh(c)-bsh))
        if abs(sh(bb)-bsh)<1e-6: bauth=bb['return'].astype(float); bauth.index=pd.to_datetime(bauth.index)
    r=s['return'].astype(float); r.index=pd.to_datetime(r.index); to=s['turnover'].astype(float); to.index=r.index
    return res,r,to,bauth,sh(s)
def run(id):
    sp=SPEC[id]; pool=sp['pool']; fq=sp['freq']
    res,r,to,bauth,ssh=load(id)
    dates=r.index; rr=rf.reindex(dates).fillna(0.0)
    out=dict(id=id,pool=pool,freq=fq,start=str(dates[0].date()),end=str(dates[-1].date()),years=round(len(r)/252,2),
             author_sharpe_match=abs(ssh-res['full']['sharpe'])<1e-9,author_bench_captured=bauth is not None,
             strategy_turnover_ann=round(float(to.mean()*252),2),default_cost_bps_per_side=sp['cdef'],benchmark_name=str(res.get('benchmark',{}).get('name','')))
    TT=sorted(set(TIERS+[sp['cdef']]))
    tiers={t:r+to*(sp['cdef']-t)/1e4 for t in TT}
    bench={}
    for t in TT:
        bench[('EW',t)]=engine(pool,dates,ew(pool),t,fq)[0]
        if sp.get('invvol'): bench[('InvVol',t)]=engine(pool,dates,invvol(pool,sp['ivlb']),t,fq)[0]
    spy=C['SPY'].pct_change().reindex(dates); spy.iloc[0]=C['SPY'].reindex(dates).iloc[0]/O['SPY'].reindex(dates).iloc[0]-1-sp['cdef']/1e4
    d=sp['cdef']; S=tiers[d]; E=bench[('EW',d)]
    comps=[('strategy',S),('EW',E),('SPY',spy)]+([('InvVol',bench[('InvVol',d)])] if sp.get('invvol') else [])
    # vol-matched static SPY/IEF-type mix: stock leg SPY, defensive leg = first bond in pool else BIL
    bond=[x for x in ['AGG','IEF','TLT'] if x in pool]; bond=bond[0] if bond else 'BIL'
    tv=S.std(); best=None
    for w in np.arange(0.05,1.0001,0.01):
        x=engine(['SPY',bond],dates,fixed([w,1-w]),d,'M')[0]
        if best is None or abs(x.std()-tv)<best[0]: best=(abs(x.std()-tv),round(float(w),2),x)
    out['volmatched_mix']=f'SPY {best[1]:.2f} / {bond} {1-best[1]:.2f} monthly'; comps.append(('VolMatchedMix',best[2]))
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
    yrs={}
    for y in sorted(set(dates.year)):
        m=dates.year==y
        if m.sum()<120: continue
        yrs[int(y)]={k:metrics(v[m],rr[m])['sharpe_ex'] for k,v in comps}
    out['per_year']=yrs
    sd={}
    for mo in [6,12,24]:
        st=dates[0]+pd.DateOffset(months=mo); m=dates>=st
        sd[f'drop_{mo}m']={k:metrics(v[m],rr[m])['sharpe_ex'] for k,v in comps}
    out['start_date_sensitivity']=sd
    out['boot_vs_EW']=boot_sharpe_diff(S,E,rr); out['boot_vs_SPY']=boot_sharpe_diff(S,spy,rr); out['boot_ci_strategy_excess']=boot_sharpe_ci(S,rr)
    if sp.get('invvol'): out['boot_vs_InvVol']=boot_sharpe_diff(S,bench[('InvVol',d)],rr)
    out['boot_vs_VolMatchedMix']=boot_sharpe_diff(S,best[2],rr)
    if bauth is not None: out['boot_vs_author_bench']=boot_sharpe_diff(S,bauth,rr)
    ex=(S-rr); sk=float(((ex-ex.mean())**3).mean()/ex.std()**3); ku=float(((ex-ex.mean())**4).mean()/ex.std()**4)
    out['skew_kurt']=[round(sk,3),round(ku,3)]
    out['dsr']={str(N):dsr(sharpe(ex),len(ex)/252,N,sk,ku) for N in NS}
    for k,v in comps[1:]:
        a=(S-v).dropna(); out.setdefault('dsr_active',{})[k]={str(N):dsr(sharpe(a),len(a)/252,N) for N in [68,3140]}
    # post-sample extension of the naive analogues (EW / InvVol) to 2025-11 for strategies whose sample ends early
    if dates[-1]<pd.Timestamp('2024-12-31'):
        ext=C.index[(C.index>dates[-1])&(C.index<='2025-11-28')]
        if len(ext)>120:
            rx=rf.reindex(ext).fillna(0.0)
            out['post_sample_naive']={'period':f'{ext[0].date()}..{ext[-1].date()}','EW':metrics(engine(pool,ext,ew(pool),d,fq)[0],rx)['sharpe_ex'],
               'InvVol':metrics(engine(pool,ext,invvol(pool,sp['ivlb']),d,fq)[0],rx)['sharpe_ex'],'SPY':metrics(C['SPY'].pct_change().reindex(ext).fillna(0),rx)['sharpe_ex']}
    json.dump(out,open(f'{BASE}/repro/results_{id}.json','w'),indent=1,default=str)
    print(json.dumps({k:out.get(k) for k in ['id','years','author_sharpe_match','author_bench_captured','benchmark_name','IS','OOS','boot_vs_EW','boot_vs_SPY','boot_vs_InvVol','boot_vs_VolMatchedMix','post_sample_naive']},default=str))
    print(' dsr',{k:v['dsr'] for k,v in out['dsr'].items()},'cost',[(r['cost_bps'],r['strat_minus_EW']) for r in tab])
if __name__=='__main__':
    for id in sys.argv[1:]: run(id)
