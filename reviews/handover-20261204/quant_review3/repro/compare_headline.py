import json,re,glob,os
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
out={}
for id in ['1077','1016','1110','1092','573']:
    d=[x for x in os.listdir(R) if x.startswith(id+'_')][0]
    a=json.loads(re.findall(r'RESULTS_JSON:\s*(\{.*\})',open(f'{R}/{d}/backtest_results.md').read())[-1])
    for mode in ['cached','fresh']:
        lg=open(f'repo_copy/{id}_{mode}/run_hooked.log').read()
        b=json.loads(re.findall(r'RESULTS_JSON:\s*(\{.*\})',lg)[-1])
        fetched=re.findall(r'DATA_FETCHED_AT:\s*(\S+)',lg)
        diffs={}
        for part in ['is','oos','full']:
            for k in ['sharpe','sharpe_excess','cagr','max_drawdown']:
                diffs[f'{part}.{k}']=abs(a[part][k]-b[part][k])
        mx=max(diffs.values())
        out[f'{id}_{mode}']=dict(fetched=fetched,max_abs_diff=mx,full_sharpe_claim=a['full']['sharpe'],full_sharpe_rerun=b['full']['sharpe'],full_sx_claim=a['full']['sharpe_excess'],full_sx_rerun=b['full']['sharpe_excess'])
        print(id,mode,fetched,f'maxdiff={mx:.2e}',round(a['full']['sharpe'],4),round(b['full']['sharpe'],4))
json.dump(out,open('repro/headline_check.json','w'),indent=1)
