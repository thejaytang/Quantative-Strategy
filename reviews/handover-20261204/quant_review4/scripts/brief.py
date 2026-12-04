import sys,re,json,os
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
def short(js):
    try: j=json.loads(js)
    except: return js[:150]
    g=lambda k: j.get(k)
    f=lambda v: 'NA' if v is None else f'{v:.3f}'
    return f"SR={f(g('sharpe'))} SRx={f(g('sharpe_excess'))} CAGR={f(g('cagr'))} vol={f(g('ann_vol'))} MDD={f(g('max_drawdown'))} TO={f(g('turnover'))}"
for pre in sys.argv[1:]:
    d=[x for x in os.listdir(R) if x.startswith(pre+'_')][0]; P=f'{R}/{d}'
    print('#####',d)
    cfg=open(f'{P}/config.yaml').read(); print(re.sub(r'\n\s*\n','\n',cfg)[:900])
    rd=open(f'{P}/README.md').read()
    m=re.search(r'## 数据与执行(.*?)\n## ',rd,re.S)
    if m:
        for l in m.group(1).strip().split('\n'):
            l=re.sub(r'\[[^\]]*\]\([^)]*\)','',l).strip()
            if l and not l.startswith(('```','/workspace','在本目录')) and 'yfinance' not in l[:60]: print('E:',l[:300])
    m=re.search(r'## (稳健性|运行与前视)[^\n]*(.*?)\n## ',rd,re.S)
    if m: print('R:',re.sub(r'\s+',' ',m.group(2))[:500])
    m=re.search(r'已知缺陷[^\n]*\n(.*)',rd,re.S)
    if m: print('D:',re.sub(r'\s+',' ',m.group(1))[:900])
    bt=open(f'{P}/backtest_results.md').read()
    for l in bt.split('\n'):
        if 'RESULTS_JSON' in l: continue
        mm=re.match(r'\s*(.*?)[:|]\s*(\{".*\})\s*$',l)
        if mm: print('L:',mm.group(1)[:60],short(mm.group(2)))
        elif re.search(r'PARAM_COMBOS|OFFICIAL|EXECUTION|data_range|LOOK_AHEAD',l): print('L:',l[:250])
    if os.path.exists(f'{P}/REVIEW_codex_self.md'):
        rv=open(f'{P}/REVIEW_codex_self.md').read(); print('SELFREV:',re.sub(r'\s+',' ',rv)[:400])
    print()
