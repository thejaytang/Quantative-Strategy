"""Round-3 independent check of the 5 strongest pending claims.
Strategy daily returns come from running byte-identical copies of the author code (repo_copy/<id>_fresh, data fetched 2026-12-04);
everything else (RF, benchmarks, placebo, cost tiers, statistics) is independent code on public Yahoo / Ken French data."""
import json, pickle, math, sys, numpy as np, pandas as pd
from qstats import metrics, boot_sharpe_diff, boot_sharpe_ci, dsr, sharpe
BASE='/workspace/handover/quant_review3'
C=pd.read_csv('data/yahoo_adjclose.csv.gz',index_col=0,parse_dates=True); O=pd.read_csv('data/yahoo_adjopen.csv.gz',index_col=0,parse_dates=True)
ff=pd.read_csv('data/french_daily.csv',index_col=0,parse_dates=True)['RF']
bil=C['BIL'].pct_change()
rf=pd.concat([ff, bil[bil.index>ff.index[-1]]]).sort_index(); rf=rf[~rf.index.duplicated()]
SPEC={
 '1077':dict(pool=['SPY','TLT','GLD','UUP'],split='2018-12-31',cdef=10,k=None,invvol=True),
 '1016':dict(pool=['SPY','TLT','GLD','VNQ'],split='2017-12-31',cdef=10,k=None,invvol=True),
 '1110':dict(pool=['AAPL','MSFT','AMZN','NVDA','GOOGL','TSLA'],split='2020-12-31',cdef=10,k=2,invvol=False),
 '1092':dict(pool='XLB XLE XLF XLI XLK XLP XLU XLV XLY EFA EEM EWJ EWU EWC IEF TLT LQD TIP GLD DBC'.split(),split='2017-12-31',cdef=5,k=4,invvol=True),
 '573':dict(pool=['AAPL','MSFT','AMZN','GOOG','GOOGL','UNH','JNJ','XOM','BRK-B','JPM'],split='2025-12-31',cdef=10,k=None,invvol=False),
}
TIERS=[0,5,10,20,40]
def first_days(idx):
    s=pd.Series(idx,index=idx); return set(s.groupby([idx.year,idx.month]).min().values)
def engine(cols,dates,weight_fn,cost_bps):
    """Monthly: weights decided with data to previous close, filled at first trading day open; cost per side on traded notional."""
    c=C.loc[:,cols].reindex(dates); o=O.loc[:,cols].reindex(dates); cp=C.loc[:,cols].shift(1).reindex(dates)
    fd=first_days(dates); cost=cost_bps/1e4; units=np.zeros(len(cols)); cash=1.0; prev=1.0; out=[]; tos=[]
    for i,d in enumerate(dates):
        to=0.0
        if d in fd or i==0:
            ov=o.loc[d].to_numpy(); val=units@ov+cash; w=weight_fn(d)
            tgt=val*w; cur=units*ov; traded=np.abs(tgt-cur).sum(); fee=traded*cost
            val2=val-fee; units=(val2*w)/ov; cash=val2-(units*ov).sum(); to=traded/val
        v=units@c.loc[d].to_numpy()+cash; out.append(v/prev-1); prev=v; tos.append(to)
    return pd.Series(out,index=dates), pd.Series(tos,index=dates)
def ew(pool): return lambda d: np.full(len(pool),1/len(pool))
def invvol(pool,lb=60):
    r=C[pool].pct_change()
    def f(d):
        h=r.loc[:d].iloc[-lb-1:-1]; v=h.std().to_numpy(); w=1/v; return w/w.sum()
    return f
def rand_k(pool,k,rng,dates):
    picks={}
    def f(d):
        if d not in picks:
            w=np.zeros(len(pool)); w[rng.choice(len(pool),k,replace=False)]=1/k; picks[d]=w
        return picks[d]
    return f
def pick_series(caps,claim_full_sharpe,claim_bench_sharpe):
    full=max(len(c) for c in caps); cand=[c for c in caps if len(c)==full]
    def sh(c): r=c['return'].to_numpy(); return r.mean()/r.std(ddof=1)*math.sqrt(252)
    s=min(cand,key=lambda c:abs(sh(c)-claim_full_sharpe))
    b=min(cand,key=lambda c:abs(sh(c)-claim_bench_sharpe)) if claim_bench_sharpe is not None else None
    return s,(b if b is not None and abs(sh(b)-claim_bench_sharpe)<1e-6 else None),sh(s)
def run(id):
    sp=SPEC[id]; pool=sp['pool']
    claim=json.load(open(f'{BASE}/repro/headline_check.json'))[f'{id}_fresh']
    caps=pickle.load(open(f'{BASE}/repo_copy/{id}_fresh/caps.pkl','rb'))
    res=json.loads(open(f'{BASE}/repo_copy/{id}_fresh/run_hooked.log').read().split('RESULTS_JSON: ')[-1])
    b=res['benchmark']; bsh=b.get('sharpe', (b.get('full') or {}).get('sharpe'))
    s,bauth,ssh=pick_series(caps,res['full']['sharpe'],bsh)
    r=s['return']; r.index=pd.to_datetime(r.index); tocol='turnover' if 'turnover' in s else 'traded_fraction'; to=s[tocol]; to.index=r.index
    dates=r.index; R={'strategy_default':r}
    out=dict(id=id,pool=pool,start=str(dates[0].date()),end=str(dates[-1].date()),years=round(len(r)/252,2),author_sharpe_match=abs(ssh-res['full']['sharpe'])<1e-9,
             strategy_turnover_ann=round(float(to.mean()*252),2),default_cost_bps_per_side=sp['cdef'])
    # cost tiers: first-order adjustment using author's own daily traded fraction
    tiers={}
    for t in TIERS: tiers[t]=r+to*(sp['cdef']-t)/1e4
    bench={}
    for t in TIERS:
        bench[('EW',t)]=engine(pool,dates,ew(pool),t)[0]
        if sp['invvol']: bench[('InvVol60',t)]=engine(pool,dates,invvol(pool),t)[0]
    spy=C['SPY'].pct_change().reindex(dates); spy.iloc[0]=C['SPY'].reindex(dates).iloc[0]/O['SPY'].reindex(dates).iloc[0]-1-sp['cdef']/1e4
    rr=rf.reindex(dates).fillna(0.0)
    tab=[]
    for t in TIERS:
        row=dict(cost_bps=t,strategy=metrics(tiers[t],rr)['sharpe_ex'],EW=metrics(bench[('EW',t)],rr)['sharpe_ex'])
        if sp['invvol']: row['InvVol60']=metrics(bench[('InvVol60',t)],rr)['sharpe_ex']
        row['SPY']=metrics(spy,rr)['sharpe_ex']; row['strat_minus_EW']=round(row['strategy']-row['EW'],4); tab.append(row)
    out['cost_table_excess_sharpe']=tab
    d=sp['cdef']; S=tiers[d]; E=bench[('EW',d)]
    out['full']={k:metrics(v,rr) for k,v in [('strategy',S),('EW',E),('SPY',spy)]+([('InvVol60',bench[('InvVol60',d)])] if sp['invvol'] else [])}
    if bauth is not None:
        ab=bauth['return']; ab.index=dates; out['author_bench_vs_my_EW_corr']=round(float(np.corrcoef(ab,E)[0,1]),4); out['author_bench_sharpe_ex_mine']=metrics(ab,rr)['sharpe_ex']
    split=pd.Timestamp(sp['split']); 
    for nm,mask in [('IS',dates<=split),('OOS',dates>split)]:
        out[nm]={k:metrics(v[mask],rr[mask])['sharpe_ex'] for k,v in [('strategy',S),('EW',E),('SPY',spy)]}
        if sp['invvol']: out[nm]['InvVol60']=metrics(bench[('InvVol60',d)][mask],rr[mask])['sharpe_ex']
    out['boot_vs_EW']=boot_sharpe_diff(S,E,rr); out['boot_vs_SPY']=boot_sharpe_diff(S,spy,rr); out['boot_ci_strategy_excess']=boot_sharpe_ci(S,rr)
    if sp['invvol']: out['boot_vs_InvVol60']=boot_sharpe_diff(S,bench[('InvVol60',d)],rr)
    ex=(S-rr); sk=float(((ex-ex.mean())**3).mean()/ex.std()**3); ku=float(((ex-ex.mean())**4).mean()/ex.std()**4)
    out['skew_kurt']=[round(sk,3),round(ku,3)]
    out['dsr']={str(N):dsr(sharpe(ex),len(ex)/252,N,sk,ku) for N in [68,197,540,1000]}
    if sp['k']:
        rng=np.random.default_rng(int(id)); vals=[]
        for _ in range(200): vals.append(metrics(engine(pool,dates,rand_k(pool,sp['k'],rng,dates),d)[0],rr)['sharpe_ex'])
        vals=np.array(vals); sx=out['full']['strategy']['sharpe_ex']
        out['placebo_random_k']=dict(k=sp['k'],draws=200,median=round(float(np.median(vals)),3),p5=round(float(np.percentile(vals,5)),3),p95=round(float(np.percentile(vals,95)),3),strategy_percentile=round(float((vals<sx).mean()*100),1))
    json.dump(out,open(f'{BASE}/repro/results_{id}.json','w'),indent=1,default=str)
    print(json.dumps({k:out[k] for k in ['id','years','full','IS','OOS','boot_vs_EW','boot_vs_SPY','cost_table_excess_sharpe','dsr','author_sharpe_match']+(['placebo_random_k'] if sp['k'] else [])},default=str)[:2500])
if __name__=='__main__':
    for id in sys.argv[1:]: run(id)
