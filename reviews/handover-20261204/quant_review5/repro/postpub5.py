"""Post-publication check (round 5): excess-Sharpe lead vs same-pool EW after the arXiv month, for the 30 whose paper predates the sample end by >=12 months."""
import json, numpy as np, pandas as pd, sys
sys.argv=['x']
import importlib.util
spec=importlib.util.spec_from_file_location('u','uniform30.py'); src=open('uniform30.py').read().split('out={}')[0]
g={}; exec(compile(src,'uniform30_head','exec'),g)
from qstats import metrics, boot_sharpe_diff
mech=json.load(open('../notes/mech_30.json')); out={}
for i,(pool,split,cb) in g['P'].items():
    a=mech[i]['arxiv']
    if not a: continue
    yy,mm=int(a[:2]),int(a[2:4]); pub=pd.Timestamp(2000+yy,mm,1)+pd.offsets.MonthEnd(0)
    r,_=g['load'](i); d=r.index
    if (d[-1]-pub).days<365: continue
    E=g['engine'](pool,d,cb); rr=g['rf'].reindex(d).fillna(0.0); m=d>pub
    s=metrics(r[m],rr[m])['sharpe_ex']; e=metrics(E[m],rr[m])['sharpe_ex']
    out[i]=dict(arxiv=a,post_from=str(d[m][0].date()),post_to=str(d[-1].date()),years=round(m.sum()/252,1),S=s,EW=e,lead=round(s-e,3),boot=boot_sharpe_diff(r[m],E[m],rr[m],B=2000))
    print(i,out[i])
json.dump(out,open('postpub5.json','w'),indent=1)
