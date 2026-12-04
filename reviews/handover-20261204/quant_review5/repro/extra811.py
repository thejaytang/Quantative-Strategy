"""811 extra: correlation of the author series with same-pool inverse-vol (252d) and EW; per-year diff vs InvVol. Independent code."""
import json, numpy as np, pandas as pd, sys
sys.argv=['x']; import repro5 as R
res,r,to,bauth,_=R.load('811'); d=r.index; rr=R.rf.reindex(d).fillna(0)
iv=R.engine(R.SPEC['811']['pool'],d,R.invvol(R.SPEC['811']['pool'],252),10,'M')[0]
e=R.engine(R.SPEC['811']['pool'],d,R.ew(R.SPEC['811']['pool']),10,'M')[0]
o=json.load(open('results_811.json'))
o['extra']=dict(corr_with_InvVol252=round(float(np.corrcoef(r,iv)[0,1]),4),corr_with_EW=round(float(np.corrcoef(r,e)[0,1]),4),
  tracking_error_vs_InvVol_ann=round(float((r-iv).std()*252**.5),4),
  per_year_minus_InvVol={int(y):round(R.metrics(r[d.year==y],rr[d.year==y])['sharpe_ex']-R.metrics(iv[d.year==y],rr[d.year==y])['sharpe_ex'],3) for y in sorted(set(d.year))})
json.dump(o,open('results_811.json','w'),indent=1,default=str); print(o['extra'])
