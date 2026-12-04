"""623 deep check (round 5): full-sample ablations by calling the author's own functions from the byte-identical copy ../repo_copy/623/
(imported as a library, file unchanged). hedge_strength=0 is the author's own 'static_only' variant, here run over the full sample."""
import sys, os, json, importlib.util, numpy as np, pandas as pd, yaml
sys.path.insert(0,os.path.dirname(__file__)); from qstats import metrics, boot_sharpe_diff
WD='/workspace/handover/quant_review5/repo_copy/623'; fn=[f for f in os.listdir(WD) if f.endswith('.py')][0]
os.chdir(WD); spec=importlib.util.spec_from_file_location('s623',os.path.join(WD,fn)); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cfg=yaml.safe_load(m._CONFIG_YAML); D={k:pd.Timestamp(v) for k,v in cfg['dates'].items()}; U=cfg['universe']; ex=cfg['execution']
market,_=m.load_market(cfg,D['warmup_start'],D['end']); tr=m.close_total_returns(market); cash=tr[cfg['cash_proxy']]
def run(model_over={},universe=U,static_w=None):
    c=cfg|{'model':cfg['model']|model_over,'universe':universe}
    t=m.build_targets(m.make_features(tr,c),tr.index,D['start'],c['model'],ex['signal_lag_sessions'])
    if static_w is not None: t=dict.fromkeys(t,static_w)
    return m.simulate(market,t,universe,D['start'],ex),t
def sx(d,mask=None):
    r=d['return']; cc=cash.loc[r.index]
    if mask is not None: r,cc=r[mask(r.index)],cc[mask(r.index)]
    return round(metrics(r,cc)['sharpe_ex'],4)
isM=lambda i:i<=D['is_end']; ooM=lambda i:i>D['is_end']
out={}
base,T=run(); ew,_=run(static_w=np.full(len(U),1/len(U)))
out['default']=dict(full=sx(base),IS=sx(base,isM),OOS=sx(base,ooM)); out['EW']=dict(full=sx(ew),IS=sx(ew,isM),OOS=sx(ew,ooM))
st,_=run({'hedge_strength':0.0}); out['static_only_full_sample']=dict(full=sx(st),IS=sx(st,isM),OOS=sx(st,ooM))
out['boot_default_vs_static_only']=boot_sharpe_diff(base['return'],st['return'],cash.loc[base.index])
W=pd.DataFrame(T,index=U).T.sort_index(); out['mean_weights']=W.mean().round(3).to_dict()
mw=W.mean().to_numpy(); sm,_=run(static_w=mw); out['static_mean_weights']=dict(full=sx(sm),IS=sx(sm,isM),OOS=sx(sm,ooM))
out['boot_default_vs_static_mean_weights']=boot_sharpe_diff(base['return'],sm['return'],cash.loc[base.index])
out['share_months_at_cap']={a:round(float((W[a]>=cfg['model']['max_weight']-1e-9).mean()),3) for a in U}
yrs={}
for y in sorted(set(base.index.year)):
    mk=lambda i,y=y:i.year==y; yrs[int(y)]=round(sx(base,mk)-sx(ew,mk),3)
out['per_year_minus_EW']=yrs
json.dump(out,open('/workspace/handover/quant_review5/repro/results_623_deep.json','w'),indent=1,default=str)
print(json.dumps(out,default=str)[:2500])
