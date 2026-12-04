import json,re
rows=json.load(open('pending_parsed.json'))
cat=open('/workspace/handover/quant_review/catalog_all_197.md').read()
catnames=set(n.replace('.py','') for n in re.findall(r'^\| \d+ \| (\S+) \|',cat,re.M))
out=[]
for r in rows:
    f=r['res']['full'];b=r['res']['benchmark'];o=r['res']['oos']
    name='_'.join(r['dir'].split('_')[1:])
    dup=any(name[:25] in c or c[:25] in name for c in catnames)
    out.append(dict(dir=r['dir'],sr=f.get('sharpe'),sx=f.get('sharpe_excess'),bsr=b.get('sharpe'),bsx=b.get('sharpe_excess'),cagr=f.get('cagr'),bcagr=b.get('cagr'),mdd=f.get('max_drawdown'),oos=o.get('sharpe'),to=f.get('turnover'),rng=r['res']['data_range'],params=r['params'],uni=(r['cfg'] or {}).get('universe') if isinstance(r['cfg'],dict) else None,dup=dup))
ids=[int(r['dir'].split('_')[0]) for r in rows]; print('id range',min(ids),max(ids),'dups',sum(o['dup'] for o in out))
def k(o,key): v=o[key]; return v if isinstance(v,(int,float)) else -99
s=sorted(out,key=lambda o:-k(o,'sr'))
for i,o in enumerate(s[:40]):
    d=(o['sx'] or 0)-(o['bsx'] or 0) if o['sx'] is not None and o['bsx'] is not None else None
    print(i+1,o['dir'][:45],round(o['sr'],3),o['sx'] and round(o['sx'],3),o['bsr'] and round(o['bsr'],3),d and round(d,3),o['rng'],o['params'],str(o['uni'])[:60],o['dup'])
json.dump(out,open('pending_summary.json','w'),default=str)
import collections
print('n sx None',sum(o['sx'] is None for o in out),'bsr None',sum(o['bsr'] is None for o in out))
sx=sorted([o for o in out if o['sx'] is not None and o['bsx'] is not None],key=lambda o:-(o['sx']-o['bsx']))
print('--- top by excess-minus-bench excess')
for o in sx[:15]: print(o['dir'][:45],round(o['sx'],3),round(o['bsx'],3),round(o['sx']-o['bsx'],3))
print('beat bench raw:',sum(1 for o in out if o['bsr'] is not None and o['sr']>o['bsr']),'of',len(out))
