"""Deep check of 1130 using the author's own functions (byte-identical copy in repo_copy/1130_cached, author's data cache).
Nothing in the author code is changed; we only call its functions with other arguments (full-history trailing-vol baseline,
other ridge penalties, asset-drop variants) and compute attribution. Output: results_1130_deep.json."""
import os, sys, json, importlib.util, numpy as np, pandas as pd, yaml
BASE='/workspace/handover/quant_review4'; WD=f'{BASE}/repo_copy/1130_cached'
sys.path.insert(0,f'{BASE}/repro'); from qstats import metrics as qm, boot_sharpe_diff
os.chdir(WD)
spec=importlib.util.spec_from_file_location('s1130',f'{WD}/strategy.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
st=yaml.safe_load(open('config.yaml')); raw,_=m.fetch_prices(st)
def run(settings, alpha):
    ds,s,ie,e=(pd.Timestamp(settings[k]) for k in ('data_start','start','is_end','end'))
    mk=m.prepare_market(raw.loc[ds:e],settings); dates=mk.closes.index
    td=dates[(dates>=s)&(dates<=e)]; last_is=dates.searchsorted(ie,side='right')-1
    f,tr=m.build_features(mk,settings['feature_windows'],settings['forecast_horizon'])
    fills,sig=m.rebalance_sessions(dates,s,e,settings['signal_lag_sessions'])
    fc=m.predict_log_vol(f,tr,sig,last_is,settings,alpha); w=m.inverse_vol_weights(fc)
    fee=(settings['transaction_cost_bps']+settings['slippage_bps'])/1e4
    daily=m.backtest(mk,td,dates[fills],w,fee)
    ewd=m.backtest(mk,td,dates[fills],np.full_like(w,1/w.shape[1]),fee)
    return dict(daily=daily,ew=ewd,w=pd.DataFrame(w,index=dates[fills],columns=settings['universe']),fc=fc,tr=tr,sig=sig,last_is=last_is,dates=dates,bill=mk.bill_returns)
out={}
base=run(st,st['ridge_alpha']); bill=base['bill']; is_end=pd.Timestamp(st['is_end'])
def sx(d,mask=None):
    r=d['return'] if isinstance(d,pd.DataFrame) else d
    if mask is not None: r=r[mask]
    ex=r-bill.reindex(r.index); return round(float(ex.mean()/ex.std(ddof=1)*np.sqrt(252)),4)
idx=base['daily'].index; ISm=idx<=is_end; OOSm=idx>is_end
variants={'model_alpha10 (official)':base}
for a in [3.0,30.0,None]:
    variants['trailing_vol_22d (no model)' if a is None else f'model_alpha{a:g}']=run(st,a)
tab={}
for k,v in variants.items():
    tab[k]=dict(full=sx(v['daily']),IS=sx(v['daily'],ISm),OOS=sx(v['daily'],OOSm))
tab['equal_weight (author bench)']=dict(full=sx(base['ew']),IS=sx(base['ew'],ISm),OOS=sx(base['ew'],OOSm))
out['variants_excess_sharpe_author_BIL']=tab
# Check against headline
out['headline_check']=dict(official_full=tab['model_alpha10 (official)']['full'],claimed=0.7543104784125922,bench_full=tab['equal_weight (author bench)']['full'],bench_claimed=0.5391036839310818)
# Bootstrap: model vs trailing-vol, model vs EW (author BIL as RF)
rr=bill.reindex(idx).fillna(0)
out['boot_model_vs_trailing']=boot_sharpe_diff(base['daily']['return'],variants['trailing_vol_22d (no model)']['daily']['return'],rr)
out['boot_model_vs_EW']=boot_sharpe_diff(base['daily']['return'],base['ew']['return'],rr)
out['boot_trailing_vs_EW']=boot_sharpe_diff(variants['trailing_vol_22d (no model)']['daily']['return'],base['ew']['return'],rr)
oos=idx>is_end
out['boot_OOS_model_vs_EW']=boot_sharpe_diff(base['daily']['return'][oos],base['ew']['return'][oos],rr[oos])
out['boot_IS_model_vs_EW']=boot_sharpe_diff(base['daily']['return'][~oos],base['ew']['return'][~oos],rr[~oos])
# weights
w=base['w']; wt=variants['trailing_vol_22d (no model)']['w']
out['avg_weights']={'IS_model':w[w.index<=is_end].mean().round(3).to_dict(),'OOS_model':w[w.index>is_end].mean().round(3).to_dict(),
                    'OOS_trailing':wt[wt.index>is_end].mean().round(3).to_dict()}
out['weight_corr_model_vs_trailing']=round(float(np.corrcoef(w.to_numpy().ravel(),wt.to_numpy().ravel())[0,1]),4)
out['mean_abs_weight_diff_model_vs_trailing']=round(float((w-wt).abs().sum(axis=1).mean()/2),4)
# per-asset buy&hold excess Sharpe by period (author's market data, close-to-close total return)
mk=m.prepare_market(raw.loc[st['data_start']:st['end']],st)
tr_ret=((mk.closes+mk.distributions)/mk.closes.shift()-1).reindex(idx)
out['asset_excess_sharpe']={a:dict(IS=sx(tr_ret[a],ISm),OOS=sx(tr_ret[a],OOSm)) for a in st['universe']}
# per-year lead model - EW
py={}
for y in sorted(set(idx.year)):
    mm=idx.year==y; py[int(y)]=dict(model=sx(base['daily'],mm),EW=sx(base['ew'],mm),trailing=sx(variants['trailing_vol_22d (no model)']['daily'],mm))
out['per_year']=py
# drop-asset variants (same author code, smaller universe)
drops={}
for a in st['universe']:
    s2=dict(st); s2['universe']=[x for x in st['universe'] if x!=a]
    v=run(s2,st['ridge_alpha'])
    drops[f'drop_{a}']=dict(model_full=sx(v['daily']),EW_full=sx(v['ew']),lead_full=round(sx(v['daily'])-sx(v['ew']),4),
                            lead_IS=round(sx(v['daily'],ISm)-sx(v['ew'],ISm),4),lead_OOS=round(sx(v['daily'],OOSm)-sx(v['ew'],OOSm),4))
out['drop_one_asset']=drops
# forecast accuracy: model vs persistence on OOS labels (same mask as author)
fc,tr,sig,last_is=base['fc'],base['tr'],base['sig'],base['last_is']; h=st['forecast_horizon']; te=sig+h
for lab,mask in [('IS',(sig+1>=base['dates'].get_loc(idx[0]))&(te<=last_is)),('OOS',(sig+1>last_is)&(te<len(base['dates'])))]:
    real=tr.iloc[te[mask]].to_numpy(); pers=tr.iloc[sig[mask]].to_numpy()
    out[f'rmse_{lab}']=dict(model=round(float(np.sqrt(np.mean((fc[mask]-real)**2))),4),persistence=round(float(np.sqrt(np.mean((pers-real)**2))),4))
json.dump(out,open(f'{BASE}/repro/results_1130_deep.json','w'),indent=1,default=str)
print(json.dumps(out,indent=0,default=str)[:6000])
