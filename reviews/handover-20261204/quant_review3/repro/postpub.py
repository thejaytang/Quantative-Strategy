import json,pickle,pandas as pd,numpy as np
import repro5 as R
from qstats import metrics
PUB={'1077':'2024-12-01','1016':'2024-05-01','1110':'2023-01-01','1092':'2026-03-01','573':'2026-08-01'}
out={}
for id,p in PUB.items():
    j=json.load(open(f'results_{id}.json')); sp=R.SPEC[id]
    caps=pickle.load(open(f'{R.BASE}/repo_copy/{id}_fresh/caps.pkl','rb'))
    res=json.loads(open(f'{R.BASE}/repo_copy/{id}_fresh/run_hooked.log').read().split('RESULTS_JSON: ')[-1])
    s,_,_=R.pick_series(caps,res['full']['sharpe'],None); r=s['return']; r.index=pd.to_datetime(r.index); d=r.index
    m=d>=pd.Timestamp(p)
    if m.sum()<60: out[id]=dict(pub=p,note='论文发表晚于回测终点，无发表后样本'); continue
    e=R.engine(sp['pool'],d,R.ew(sp['pool']),sp['cdef'])[0]; rr=R.rf.reindex(d).fillna(0); spy=R.C['SPY'].pct_change().reindex(d)
    out[id]=dict(pub=p,days=int(m.sum()),strategy=metrics(r[m],rr[m])['sharpe_ex'],EW=metrics(e[m],rr[m])['sharpe_ex'],SPY=metrics(spy[m],rr[m])['sharpe_ex'])
    j['post_publication']=out[id]; json.dump(j,open(f'results_{id}.json','w'),indent=1,default=str)
print(json.dumps(out,indent=0))
