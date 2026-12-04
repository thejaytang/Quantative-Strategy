"""Compact brief for manual review (round 4): config (lists truncated), key log lines, self-review verdict + main issues."""
import sys,re,os,json,yaml
R='/workspace/quant_repo_staging/Quantative-Strategy/pending'
def sj(js):
    try: j=json.loads(js)
    except Exception: return js[:120]
    if not isinstance(j,dict): return str(j)[:120]
    if 'sharpe' not in j and 'full' in j and isinstance(j['full'],dict): j=j['full']
    f=lambda v: 'NA' if not isinstance(v,(int,float)) else f'{v:.3f}'
    return f"SR={f(j.get('sharpe'))} SRx={f(j.get('sharpe_excess'))} CAGR={f(j.get('cagr'))} vol={f(j.get('ann_vol'))} MDD={f(j.get('max_drawdown'))} TO={f(j.get('turnover'))}"
def trunc(o):
    if isinstance(o,list): return o if len(o)<=8 else o[:6]+[f'...(+{len(o)-6})']
    if isinstance(o,dict): return {k:trunc(v) for k,v in o.items()}
    return o
for pre in sys.argv[1:]:
    d=[x for x in os.listdir(R) if x.startswith(pre+'_')][0]; P=f'{R}/{d}'
    print('#####',d)
    try: print('CFG:',json.dumps(trunc(yaml.safe_load(open(f'{P}/config.yaml'))),ensure_ascii=False,default=str)[:900])
    except Exception as e: print('CFG err',e)
    rd=open(f'{P}/README.md').read()
    m=re.search(r'## 数据[^\n]*\n(.*?)\n## ',rd,re.S)
    if m: print('EXEC:',re.sub(r'\[[^\]]*\]\([^)]*\)','',re.sub(r'\s+',' ',m.group(1)))[:700])
    m=re.search(r'已知缺陷[^\n]*\n(.*)',rd,re.S)
    if m: print('DEF:',re.sub(r'\s+',' ',m.group(1))[:500])
    bt=open(f'{P}/backtest_results.md').read()
    for l in bt.split('\n'):
        if 'RESULTS_JSON' in l: continue
        mm=re.match(r'\s*(.*?)[:|]?\s*(\{".*\})\s*$',l)
        if mm: print('L:',mm.group(1)[:50],sj(mm.group(2)))
        elif re.search(r'PARAM_COMBOS|LOOK.?AHEAD|SPLIT|OOS_START|BENCH',l): print('L:',l[:200])
    if os.path.exists(f'{P}/REVIEW_codex_self.md'):
        rv=open(f'{P}/REVIEW_codex_self.md').read()
        c=re.findall(r'结论[：:]\s*(\S+)',rv)[:1]
        mi=re.search(r'##\s*主要问题(.*?)(\n## |$)',rv,re.S)
        print('SELF:',c, re.sub(r'\s+',' ',mi.group(1))[:500] if mi else '')
    else: print('SELF: none')
    print()
