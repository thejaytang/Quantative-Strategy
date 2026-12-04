"""One-off: export the author daily return / turnover series already captured by quant_review3/4
(caps.pkl from byte-identical author-code reruns on 2026-12-04 Yahoo data) to plain CSV, and build a
merged public-data snapshot (Yahoo adj close/open + Ken French RF) with sha256 hashes.
Run with the interpreter that wrote caps.pkl (pandas 3.1.x): python3
Read-only w.r.t. quant_review*/ and every git repo; writes only under quant_redo/."""
import json, pickle, math, hashlib, os, pandas as pd, numpy as np
H='/workspace/handover'; OUT=os.path.dirname(os.path.abspath(__file__))
SRC={'1130':f'{H}/quant_review4/repo_copy/1130_fresh','924':f'{H}/quant_review4/repo_copy/924_fresh','1016':f'{H}/quant_review3/repo_copy/1016_fresh'}
def sh(c): r=c['return'].to_numpy(float); return r.mean()/r.std(ddof=1)*math.sqrt(252)
meta={}
for id,d in SRC.items():
    res=json.loads(open(f'{d}/run_hooked.log').read().split('RESULTS_JSON: ')[-1])
    caps=pickle.load(open(f'{d}/caps.pkl','rb'))
    full=max(len(c) for c in caps); cand=[c for c in caps if len(c)==full]
    s=min(cand,key=lambda c:abs(sh(c)-res['full']['sharpe']))
    b=res['benchmark']; bsh=b.get('sharpe',(b.get('full') or {}).get('sharpe'))
    bc=[c for c in cand if bsh is not None and abs(sh(c)-bsh)<1e-6]
    df=pd.DataFrame({'ret':s['return'].astype(float).to_numpy(),'turnover':s['turnover'].astype(float).to_numpy()},index=pd.to_datetime(s.index))
    if bc: df['author_bench_ret']=bc[0]['return'].astype(float).to_numpy()
    df.index.name='date'; df.to_csv(f'{OUT}/series/{id}_daily.csv',float_format='%.10g')
    meta[id]=dict(source=d,author_full_sharpe=res['full']['sharpe'],captured_sharpe=float(sh(s)),match=bool(abs(sh(s)-res['full']['sharpe'])<1e-9),
                  n=len(df),start=str(df.index[0].date()),end=str(df.index[-1].date()),has_author_bench=bool(bc))
json.dump(meta,open(f'{OUT}/series/extract_meta.json','w'),indent=1)
# merged snapshot
q4=f'{H}/quant_review4/repro/data'; q3=f'{H}/quant_review3/repro/data'
snap={}
for kind in ['adjclose','adjopen']:
    a=pd.read_csv(f'{q4}/yahoo_{kind}.csv.gz',index_col=0,parse_dates=True); b=pd.read_csv(f'{q3}/yahoo_{kind}.csv.gz',index_col=0,parse_dates=True)
    common=[c for c in b.columns if c in a.columns]
    idx=a.index.intersection(b.index)
    diffs={c:float(np.nanmax(np.abs(a.loc[idx,c]/b.loc[idx,c]-1))) for c in common}
    m=a.combine_first(b)  # prefer quant_review4 values where both exist
    m.index.name='date'
    p=os.path.join(os.path.dirname(OUT),'data',f'yahoo_{kind}.csv.gz'); m.to_csv(p,float_format='%.8g',compression={'method':'gzip','mtime':0})
    snap[kind]=dict(cols=list(m.columns),max_rel_diff_between_snapshots=diffs)
ff=pd.read_csv(f'{q4}/french_daily.csv',index_col=0,parse_dates=True); ff.index.name='date'
ff.to_csv(os.path.join(os.path.dirname(OUT),'data','french_daily.csv'))
json.dump(snap,open(os.path.join(os.path.dirname(OUT),'data','merge_notes.json'),'w'),indent=1)
print(json.dumps(meta,indent=1))
print({k:max(v['max_rel_diff_between_snapshots'].values()) for k,v in snap.items()})
