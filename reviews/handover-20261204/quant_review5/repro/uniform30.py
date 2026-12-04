"""Round 5: uniform independent comparison for all 30. Strategy daily returns = author code rerun (byte-identical copy; 587 via the
documented assert-tolerance variant). Comparators are independent: same-pool equal weight (monthly, first-session open fill, cost per side =
author default friction; assets enter once they have 63 sessions of history), SPY buy&hold, and Ken French RF. Bootstrap B=2000 (21d blocks)."""
import json, glob, pickle, math, numpy as np, pandas as pd, sys
from qstats import metrics, boot_sharpe_diff, dsr, sharpe
B='/workspace/handover/quant_review5'
C=pd.concat([pd.read_csv('data/yahoo_adjclose.csv.gz',index_col=0,parse_dates=True),pd.read_csv('data/yahoo_extra_close.csv.gz',index_col=0,parse_dates=True)],axis=1)
O=pd.concat([pd.read_csv('data/yahoo_adjopen.csv.gz',index_col=0,parse_dates=True),pd.read_csv('data/yahoo_extra_open.csv.gz',index_col=0,parse_dates=True)],axis=1)
ff=pd.read_csv('data/french_daily.csv',index_col=0,parse_dates=True)['RF']; bil=C['BIL'].pct_change()
rf=pd.concat([ff,bil[bil.index>ff.index[-1]]]).sort_index(); rf=rf[~rf.index.duplicated()]
SECT9='XLB XLE XLF XLI XLK XLP XLU XLV XLY'.split(); SECT11=SECT9+['XLC','XLRE']
STK='MSFT AAPL AMZN META BRK-B JPM GOOG JNJ PG XOM V T HD VZ BAC MA DIS INTC CVX MRK'.split()
P={ # pool, IS end, default friction per side (bps)
'811':(['VTI','IWM','AGG','LQD','MUB','DBC','GLD'],'2016-12-30',10),'587':(['SPY','TLT','GLD','VNQ'],'2018-12-31',10),'701':(STK,'2025-07-31',10),
'589':(['SPY','QQQ','DIA','MDY','GLD','SLV','USO','DBC'],'2021-12-31',7),'590':(['SPY','QQQ','IWM','EFA','EEM','IEF','GLD'],'2020-12-31',5),
'579':(SECT11,'2024-12-31',5),'706':(SECT9,'2018-12-31',7),'492':(SECT11,'2019-12-31',7),'668':(['SPY','IEF','TLT','GLD'],'2019-12-31',5),
'584':(['SPY','IEF'],'2017-12-29',5),'810':(['SPY','TLT','GLD','VNQ'],'2018-12-31',5),'585':(['SPY','QQQ','IWM','EFA','IEF','TLT','GLD'],'2016-12-30',10),
'718':(['SPY','TLT','GLD','IWM','EEM'],'2017-12-29',5),'609':(['SPY','TLT','GLD','BIL'],'2020-04-30',10),'667':(SECT9,'2019-12-31',10),
'578':(SECT9,'2021-12-31',5),'692':(SECT9,'2017-12-29',5),'546':(['XLK','XLF','XLE','XLV'],'2017-12-29',7),'818':(SECT11,'2024-12-31',5),
'623':(['SPY','EFA','TLT','GLD','DBC','VNQ'],'2018-12-31',8),'547':(['XLK','XLF','XLE','XLV'],'2017-12-29',5),'719':(['SPY','TLT','GLD','IWM','EEM'],'2018-12-31',10),
'807':(SECT9,'2018-12-31',5),'716':(SECT9,'2017-12-29',5),'656':(['SPY','IWM','EFA','TLT','DBC','GLD'],'2018-12-31',5),'544':(SECT9,'2017-12-29',5),
'673':(SECT9,'2017-12-29',5),'588':(SECT9,'2016-12-31',10),'339':(['SPY','QQQ','IWM','TLT','GLD','DBC'],'2019-12-31',5),'480':(SECT11,'2022-12-30',8)}
def engine(cols,dates,cost_bps):
    c=C[cols].reindex(dates); o=O[cols].reindex(dates); hist=C[cols].notna().rolling(63).sum()>=63
    s=pd.Series(dates,index=dates); fd=set(s.groupby([dates.year,dates.month]).min().values)
    units=np.zeros(len(cols)); cash=1.0; prev=1.0; out=[]
    for i,d in enumerate(dates):
        if d in fd or i==0:
            ok=(hist.reindex([d]).iloc[0].to_numpy()) & o.loc[d].notna().to_numpy() & c.loc[d].notna().to_numpy()
            ov=np.nan_to_num(o.loc[d].to_numpy()); val=units@ov+cash; w=ok/ok.sum()
            tgt=val*w; traded=np.abs(tgt-units*ov).sum(); val2=val-traded*cost_bps/1e4
            units=np.where(ok,(val2*w)/np.where(ov>0,ov,1),0.0); cash=val2-(units*ov).sum()
        v=units@np.nan_to_num(c.loc[d].to_numpy())+cash; out.append(v/prev-1); prev=v
    return pd.Series(out,index=dates)
def load(i):
    lp=[p for p in sorted(glob.glob(f'{B}/repo_copy/{i}/run_hooked.log')+glob.glob(f'{B}/repo_copy/{i}_variant/run_hooked.log')) if 'RESULTS_JSON' in open(p).read()][-1]
    res=json.loads(open(lp).read().split('RESULTS_JSON: ')[-1].strip().split('\n')[0]); wd=lp.rsplit('/',1)[0]
    caps=[]
    for n,a,b in pickle.load(open(f'{wd}/caps.pkl','rb')):
        if not hasattr(a,'columns'): continue
        if 'return' in a.columns: caps.append(a)
        elif 'daily_return' in a.columns: caps.append(a.rename(columns={'daily_return':'return'}))
        elif 'log_return' in a.columns: x=a.copy(); x['return']=np.expm1(x['log_return']); caps.append(x)
    full=max(len(c) for c in caps); cand=[c for c in caps if len(c)==full]
    sh=lambda c:(lambda r:r.mean()/r.std(ddof=1)*math.sqrt(252))(c['return'].to_numpy(float))
    s=min(cand,key=lambda c:abs(sh(c)-res['full']['sharpe'])); r=s['return'].astype(float); r.index=pd.to_datetime(r.index)
    return r,abs(sh(s)-res['full']['sharpe'])
out={}
for i,(pool,split,cb) in P.items():
    r,err=load(i); d=r.index; rr=rf.reindex(d).fillna(0.0); E=engine(pool,d,cb)
    spy=C['SPY'].pct_change().reindex(d).fillna(0.0)
    sp=pd.Timestamp(split); isM=d<=sp; ooM=d>sp
    f=lambda x,mk=slice(None): metrics(x[mk],rr[mk])['sharpe_ex']
    o=dict(pool=pool,start=str(d[0].date()),end=str(d[-1].date()),years=round(len(d)/252,1),series_match_err=err,
           S=f(r),EW=f(E),SPY=f(spy),S_IS=f(r,isM),EW_IS=f(E,isM),S_OOS=f(r,ooM),EW_OOS=f(E,ooM),SPY_OOS=f(spy,ooM),
           vol=round(float(r.std()*252**.5),3),EW_vol=round(float(E.std()*252**.5),3))
    o['lead_EW']=round(o['S']-o['EW'],3); o['lead_EW_IS']=round(o['S_IS']-o['EW_IS'],3); o['lead_EW_OOS']=round(o['S_OOS']-o['EW_OOS'],3); o['lead_SPY']=round(o['S']-o['SPY'],3)
    o['boot_EW']=boot_sharpe_diff(r,E,rr,B=2000); o['boot_SPY']=boot_sharpe_diff(r,spy,rr,B=2000)
    ex=r-rr; o['dsr3140']=dsr(sharpe(ex),len(ex)/252,3140)['dsr']
    out[i]=o; print(i,o['years'],'S',o['S'],'EW',o['EW'],'lead',o['lead_EW'],'IS',o['lead_EW_IS'],'OOS',o['lead_EW_OOS'],'SPY',o['lead_SPY'],'CI',o['boot_EW']['ci95'],'dsr',o['dsr3140'],flush=True)
json.dump(out,open(f'{B}/repro/uniform30.json','w'),indent=1,default=str)
