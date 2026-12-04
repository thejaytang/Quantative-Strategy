import json,re
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
top=json.load(open('top30.json')); M={m['dir']:m for m in json.load(open('metrics_top30.json'))}
for d in top:
    bt=open(f'{R}/{d}/backtest_results.md').read(); got={}
    for l in bt.split('\n'):
        if 'RESULTS_JSON' in l: continue
        m=re.search(r'"sharpe_excess":\s*([-\d.e]+)',l)
        if not m: continue
        lab=l.split('{')[0].strip().lower()
        isb=bool(re.search(r'bench|spy|dia|equal|60|same|buy and hold|bh',lab))
        per='oos' if 'oos' in lab else ('is' if re.search(r'\bis\b',lab) else ('full' if 'full' in lab else None))
        if isb and per: got[per]=float(m.group(1))
    M[d]['b_is_sx']=M[d]['b_is_sx'] if M[d]['b_is_sx'] is not None else got.get('is')
    M[d]['b_oos_sx']=M[d]['b_oos_sx'] if M[d]['b_oos_sx'] is not None else got.get('oos')
    r=M[d]; r['oos_lead_x']=None if (r['b_oos_sx'] is None or r['oos_sx'] is None) else r['oos_sx']-r['b_oos_sx']
    r['is_lead_x']=None if (r['b_is_sx'] is None or r['is_sx'] is None) else r['is_sx']-r['b_is_sx']
    print(d[:30],r['b_is_sx'],r['b_oos_sx'],r['is_lead_x'] and round(r['is_lead_x'],3),r['oos_lead_x'] and round(r['oos_lead_x'],3))
json.dump(list(M.values()),open('metrics_top30.json','w'),indent=1)
