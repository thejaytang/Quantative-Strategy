import json,re
rows=json.load(open('pending_parsed.json'))
cat=open('/workspace/handover/quant_review/catalog_all_197.md').read()
catmap={n.replace('.py',''):i for i,n in re.findall(r'^\| (\d+) \| (\S+) \|',cat,re.M)}
def bsh(b,key):
    if key in b: return b.get(key)
    f=b.get('full')
    if isinstance(f,dict): return f.get(key)
    return None
out=[]
for r in rows:
    res=r['res'];f=res['full'];b=res['benchmark'];o=res['oos'];i=res['is']
    name='_'.join(r['dir'].split('_')[1:])
    cov=catmap.get(name)
    bname=b.get('name') or b.get('ticker') or b.get('symbol') or b.get('tickers') or ''
    out.append(dict(dir=r['dir'],id=r['id'],covered_by=cov,sr=f.get('sharpe'),sx=f.get('sharpe_excess'),bsr=bsh(b,'sharpe'),bsx=bsh(b,'sharpe_excess'),
      cagr=f.get('cagr'),bcagr=bsh(b,'cagr'),mdd=f.get('max_drawdown'),vol=f.get('ann_vol'),is_sr=i.get('sharpe'),oos_sr=o.get('sharpe'),oos_sx=o.get('sharpe_excess'),
      to=f.get('turnover'),ntr=f.get('n_trades'),rng=res['data_range'],params=r['params'],bname=str(bname),uni=(r['cfg'] or {}).get('universe') if isinstance(r['cfg'],dict) else None))
json.dump(out,open('pending_summary.json','w'),default=str,indent=0)
print('covered',sum(1 for o in out if o['covered_by']), 'bsr None',sum(o['bsr'] is None for o in out))
el=[o for o in out if not o['covered_by']]
s=sorted(el,key=lambda o:-(o['sr'] if isinstance(o['sr'],(int,float)) else -9))
for n,o in enumerate(s[:36]):
    d=None if o['bsx'] is None else o['sx']-o['bsx']
    print(n+1,o['dir'][:44],round(o['sr'],3),round(o['sx'],3),o['bsr'] and round(o['bsr'],3),d and round(d,3),o['bname'][:20],o['params'],str(o['uni'])[:50])
