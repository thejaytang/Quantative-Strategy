"""Pick top-30 not-yet-deep-reviewed strategies/ by header full excess Sharpe (est. from raw if missing)."""
import json, pandas as pd, numpy as np
d=json.load(open('../notes/parsed_197.json'))
R1=set('106 107 122 125 126 130 148 185 304 336 350 391 463 504 538 543'.split()); R2=set('100 323 463 504'.split())
ff=pd.read_csv('/workspace/handover/quant_review4/repro/data/french_daily.csv',index_col=0,parse_dates=True)['RF']
def rf_ann(a,b):
    if not a or not b: return None
    s=ff[(ff.index>=a)&(ff.index<=b)]; return float(s.mean()*252)
rows=[]
for x in d:
    f=x['full']; b=x['bench']
    rfa=rf_ann(x['start'],x['end'])
    sx=f.get('sharpe_excess'); est=False
    if sx is None and rfa is not None and f.get('ann_vol'): sx=f['sharpe']-rfa/f['ann_vol']; est=True
    bsx=b.get('sharpe_excess'); best=False
    if bsx is None and rfa is not None and b.get('ann_vol'): bsx=b['sharpe']-rfa/b['ann_vol']; best=True
    x.update(sx=sx,sx_est=est,bsx=bsx,bsx_est=best,lead=(None if sx is None or bsx is None else sx-bsx),rf_ann=rfa,
             reviewed=('R1' if x['id'] in R1 else '')+('R2' if x['id'] in R2 else ''))
    rows.append(x)
json.dump(rows,open('../notes/all_197_metrics.json','w'),ensure_ascii=False,indent=1)
cand=[x for x in rows if x['status']!='INVALID' and not x['reviewed'] and x['sx'] is not None]
cand.sort(key=lambda x:-x['sx'])
top=cand[:30]
json.dump([x['id'] for x in top],open('../top30.json','w'))
print('candidates',len(cand),'(excluded INVALID',sum(x['status']=='INVALID' for x in rows),'reviewed',sum(bool(x['reviewed']) for x in rows),')')
for k,x in enumerate(top,1):
    print(k,x['id'],x['status'],x['file'][4:40],'sx=%.3f%s'%(x['sx'],'e' if x['sx_est'] else ''),'bsx=%.3f'%x['bsx'],'lead=%+.3f'%x['lead'],'raw=%.3f'%x['full']['sharpe'],x['start'],x['end'],x['params'],x['bench_name'],x['flags'])
print('--- next by lead among rest')
for x in sorted(cand[30:],key=lambda x:-(x['lead'] or -9))[:8]: print(x['id'],round(x['sx'],3),round(x['lead'],3))
