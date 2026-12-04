"""587 deep check (round 5): ablations run by calling the author's own functions from the byte-identical copy ../repo_copy/587/
(the file is imported as a library; nothing in it is edited). Ablations are monkeypatches in THIS script only."""
import sys, os, re, json, importlib.util, numpy as np, pandas as pd, yaml
from dataclasses import replace
sys.path.insert(0,os.path.dirname(__file__)); from qstats import metrics, boot_sharpe_diff
WD='/workspace/handover/quant_review5/repo_copy/587'; fn=[f for f in os.listdir(WD) if f.endswith('.py')][0]
os.chdir(WD); spec=importlib.util.spec_from_file_location('s587',os.path.join(WD,fn)); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cfg=yaml.safe_load(m._CONFIG_YAML); U=cfg['universe']; D={k:pd.Timestamp(v) for k,v in cfg['dates'].items()}
mc=cfg['model']; model=m.Model(**(mc|{'ar_orders':tuple(mc['ar_orders'])})); ex=m.Execution(**cfg['execution'])
quotes,_,_=m.load_quotes([*U,'BIL'],D['data_start'],D['sample_end'])
_,_,_,gross=m.split_adjusted_panels(quotes); cash=gross['BIL']-1
def run(universe=U,mdl=model,eq=False,targets=None):
    if targets is None: res,t,sch=m.evaluate(quotes,universe,D['sample_start'],mdl,ex,equal_weight=eq)
    else:
        opens,closes,dist,_=m.split_adjusted_panels(quotes); res=m.simulate(opens[universe],closes[universe],dist[universe],targets,D['sample_start'],ex); t=targets
    return res,t
def sx(res,mask=None):
    r=res['return']; c=cash.loc[r.index]
    if mask is not None: r,c=r[mask(r.index)],c[mask(r.index)]
    return round(metrics(r,c)['sharpe_ex'],4)
isM=lambda i:i<=D['is_end']; ooM=lambda i:i>D['is_end']
out={}
base,T=run(); ew,_=run(eq=True)
out['default']=dict(full=sx(base),IS=sx(base,isM),OOS=sx(base,ooM)); out['EW']=dict(full=sx(ew),IS=sx(ew,isM),OOS=sx(ew,ooM))
W=pd.DataFrame(T,index=U).T.sort_index(); out['mean_weights']=W.mean().round(3).to_dict(); out['weight_std']=W.std().round(3).to_dict()
out['share_months_at_cap']={a:round(float((W[a]>=mc['max_weight']-1e-9).mean()),3) for a in U}
# static mix at the strategy's average weights, same simulator and fill dates
mw=W.mean().to_numpy(); st,_=run(targets={d:mw for d in T}); out['static_mean_weights']=dict(full=sx(st),IS=sx(st,isM),OOS=sx(st,ooM))
out['boot_default_vs_static_mean_weights']=boot_sharpe_diff(base['return'],st['return'],cash.loc[base.index])
# zero-mean ablation: same Bayesian covariance, but tail_weights gets mean=0 (pure tail-risk minimisation)
orig=m.tail_weights
m.tail_weights=lambda mean,cov,mdl: orig(np.zeros_like(mean),cov,mdl)
z,_=run(); out['ablation_zero_mean']=dict(full=sx(z),IS=sx(z,isM),OOS=sx(z,ooM))
m.tail_weights=orig
# drop each asset
for a in U:
    u=[x for x in U if x!=a]; r,_=run(universe=u); e,_=run(universe=u,eq=True)
    out[f'drop_{a}']=dict(strategy=sx(r),EW=sx(e),lead=round(sx(r)-sx(e),4),OOS_lead=round(sx(r,ooM)-sx(e,ooM),4))
# post-publication (arXiv 2510.07180, Oct 2025): not available; sample ends 2025-12-31
yrs={}
for y in sorted(set(base.index.year)):
    mk=lambda i,y=y:i.year==y; yrs[int(y)]=round(sx(base,mk)-sx(ew,mk),3)
out['per_year_minus_EW']=yrs
json.dump(out,open('/workspace/handover/quant_review5/repro/results_587_deep.json','w'),indent=1,default=str)
print(json.dumps(out,default=str)[:3000])
