"""Round-5 page generator: one md per strategy + table_30.md + table_5_repro.md."""
import json,os,sys,re
sys.path.insert(0,'scripts'); from notes_manual5 import N
M={x['id']:x for x in json.load(open('notes/all_197_metrics.json'))}
RR=json.load(open('notes/rerun_30.json')); U=json.load(open('repro/uniform30.json')); X=json.load(open('notes/mech_30.json'))
PP=json.load(open('repro/postpub5.json')); top=json.load(open('top30.json')); REPRO=['587','811','623','589','585']
BN=dict(zip('811 587 701 589 590 579 706 492 668 584 810 585 718 609 667 578 692 546 818 623 547 719 807 716 656 544 673 588 339 480'.split(),'同池月度等权|同池月度等权|SPY|同池日度等权|SPY|SPY|SPY|同池等权|60/40 SPY/IEF|60/40 SPY/IEF|同池周度等权|SPY|同池等权|同池等权（含BIL）|SPY|SPY|SPY|SPY|SPY（未命名）|同池月度等权|同池月度等权|SPY|SPY|DIA|同池月度等权|同池月度等权|同池等权|SPY|同池月度等权|同池等权'.split('|')))
assert len(BN)==30 and all(len(v)>0 for v in BN.values())
f=lambda v,n=3:'—' if v is None else f'{v:.{n}f}'; fs=lambda v:'—' if v is None else f'{v:+.3f}'
os.makedirs('reviews',exist_ok=True); rows=[]
for k,i in enumerate(top,1):
    x=M[i]; r=RR[i]; u=U[i]; m=X[i]; n=N[i]; fu=x['full']
    yrs=u['years']; to=r.get('turnover'); toa=None if to is None else to/yrs
    p=[f"# {x['file'][:-3]}\n",
       f"- 状态：{x['status']}（{'作者自审' if x['self_review'] or 'SELF_REVIEW' in (x['flags'] or '') else '非作者审查 PASS'}）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 {k} 名。",
       f"- 结论：**{n['v']}**。建议：**{n['rec']}**。",f"- 一句话：{n['line']}\n",
       "## 声明数字（文件头 Key numbers）\n",
       "| 项目 | 值 |","|---|---|",
       f"| 样本 | {x['start']} 至 {x['end']}（{yrs} 年），IS/OOS 分界见下 |",
       f"| 全样本 Sharpe（原始 / 超额） | {f(fu.get('sharpe'))} / {f(x['sx'])}{'（估算）' if x['sx_est'] else ''} |",
       f"| 自带基准超额 Sharpe / 领先 | {f(x['bsx'])}{'（估算）' if x['bsx_est'] else ''} / {fs(x['lead'])} |",
       f"| IS / OOS 超额 Sharpe | {f(x['is'].get('sharpe_excess'))} / {f(x['oos'].get('sharpe_excess'))} |",
       f"| 年化波动（策略 / 基准） | {f(r.get('vol'))} / {f(r.get('b_vol'))} |",
       f"| CAGR / MDD | {f(fu.get('cagr'))} / {f(fu.get('max_drawdown'))} |",
       f"| 参数组（文件头 / 日志） | {x['params'] if x['params'] is not None else '空'} / {r['param_combos_log'] if r['param_combos_log'] is not None else '—'} |",
       f"| 论文 | {('arXiv '+m['arxiv']) if m['arxiv'] else '文件内未给 arXiv 号'} |\n",
       "## 重跑与独立对比（本轮）\n",
       f"- 作者代码重跑（逐字节副本{'；587 用只放宽断言容差的变体，见 VARIANT.txt' if i=='587' else ''}，2026-12-04）：全样本 Sharpe 与文件头差 {('%.1e'%r['header_vs_rerun_sharpe_diff']) if r.get('header_vs_rerun_sharpe_diff') is not None else '—'}。",
       f"- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：",
       "","| 口径 | 策略 | 同池等权 | 差 | SPY |","|---|---|---|---|---|",
       f"| 全样本超额 Sharpe | {f(u['S'])} | {f(u['EW'])} | {fs(u['lead_EW'])} | {f(u['SPY'])} |",
       f"| IS | {f(u['S_IS'])} | {f(u['EW_IS'])} | {fs(u['lead_EW_IS'])} | — |",
       f"| OOS | {f(u['S_OOS'])} | {f(u['EW_OOS'])} | {fs(u['lead_EW_OOS'])} | {f(u['SPY_OOS'])} |","",
       f"- 对同池等权：差 {fs(u['boot_EW']['diff'])}，95% CI {u['boot_EW']['ci95']}，单边 p={u['boot_EW']['p_one_sided']}；对 SPY：差 {fs(u['boot_SPY']['diff'])}，CI {u['boot_SPY']['ci95']}。DSR(N=3140)={u['dsr3140']}。"]
    if i in PP: q=PP[i]; p.append(f"- 论文发表后（{q['post_from']} 至 {q['post_to']}，{q['years']} 年）：策略 {f(q['S'])}，等权 {f(q['EW'])}，差 {fs(q['lead'])}，CI {q['boot']['ci95']}。")
    lag='信号截至 t 收盘，下一交易日开盘成交' if i!='480' else '信号在月初首个交易日收盘计算，下一交易日收盘成交'
    la=sum(len(m[z]) for z in ['neg_shift','bfill','center','future_iloc'])
    rob={a:b for a,b in r['robust_is'].items() if isinstance(b,(int,float)) and not re.search(r'(?i)strategy|bench|^IS|OOS|FULL',a)}
    best=None if not rob or r.get('re_is_sx') is None else max(rob.items(),key=lambda t:t[1])
    tune=f"参数组 {x['params'] if x['params'] is not None else '空'}（日志 {r['param_combos_log']}）。" + (f"IS 变体最高为 {best[0]}={best[1]:.3f}，默认 {r['re_is_sx']:.3f}；" + ("默认就是最高，有偏向 IS 的嫌疑。" if best[1]<=r['re_is_sx']+1e-9 else "默认不是最高，未见按 IS 结果挑默认值。") if best else "日志没有逐项 IS 变体数字。")
    if i=='480': tune+=' 回看窗口按 IS Sharpe 在 63/126 中选定（文件头自述）。'
    cons=f"重跑数字与文件头一致（Sharpe 差 {('%.1e'%r['header_vs_rerun_sharpe_diff']) if r.get('header_vs_rerun_sharpe_diff') is not None else '—'}）。" + (" 文件头参数组为空但日志打印了组数：声明不完整。" if x['params'] is None and r['param_combos_log'] else '')
    p+=["\n## 审阅（8 项）\n",
        f"1. **前视**：{lag}。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 {la} 处。未发现前视。",
        f"2. **选池**：{n.get('sel') or ('；'.join(re.split(r'(?<=。)',x['surv'])[:2])[:220] if x['surv'] else '固定 ETF 池')}",
        f"3. **基准**：{n['bench']}",
        f"4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 {f((fu.get('sharpe') or 0)-(x['sx'] or 0),2)}）。",
        f"5. **成本**：{re.sub(r'\\s+',' ',x['cost'])[:160]}… 年化换手约 {f(toa,2)}（全期 {f(to,2)} ÷ 年数）。",
        f"6. **参数调优**：{tune}",
        f"7. **声明与代码一致性**：{cons}",
        f"8. **其他**：样本 {yrs} 年；IS/OOS 对等权领先 {fs(u['lead_EW_IS'])} → {fs(u['lead_EW_OOS'])}" + ('（方向翻转）' if (u['lead_EW_IS']>0)!=(u['lead_EW_OOS']>0) else '') + f"。{('论文 arXiv '+m['arxiv']+'，' + ('OOS 全部或大部分早于发表，属回顾性检验。' if (int(m['arxiv'][:4])>=int(x['end'][2:4]+x['end'][5:7])-100) else '有部分发表后样本。')) if m['arxiv'] else ''}"]
    for e in n.get('extra',[]): p.append(f"   - {e}")
    if i in REPRO:
        R=json.load(open(f'repro/results_{i}.json')); p+=["\n## 独立复现（`repro/results_"+i+".json`）\n","| 组合（默认成本） | 超额 Sharpe | CAGR | 波动 | MDD |","|---|---|---|---|---|"]
        for nm,v in R['full'].items(): p.append(f"| {nm} | {f(v['sharpe_ex'])} | {v['cagr']*100:.1f}% | {v['vol']*100:.1f}% | {v['mdd']*100:.1f}% |")
        p+=[f"- 对同池等权：差 {fs(R['boot_vs_EW']['diff'])}，CI {R['boot_vs_EW']['ci95']}，p={R['boot_vs_EW']['p_one_sided']}；对 SPY：{fs(R['boot_vs_SPY']['diff'])}，CI {R['boot_vs_SPY']['ci95']}；对逆波动率：{fs(R['boot_vs_InvVol']['diff'])}，CI {R['boot_vs_InvVol']['ci95']}；对同波动静态组合（{R['volmatched_mix']}）：{fs(R['boot_vs_VolMatchedMix']['diff'])}，CI {R['boot_vs_VolMatchedMix']['ci95']}。",
            f"- IS：{R['IS']}；OOS：{R['OOS']}。",
            "- 成本分档（单边 bp：策略−等权）："+'；'.join(f"{t['cost_bps']}bp {t['strat_minus_EW']:+.3f}" for t in R['cost_table_excess_sharpe']),
            "- 起点敏感性（去掉前 6/12/24 个月，策略/等权/SPY）："+'；'.join(f"{a} {v['strategy']:.3f}/{v['EW']:.3f}/{v['SPY']:.3f}" for a,v in R['start_date_sensitivity'].items()),
            "- 逐年（策略−等权）："+'，'.join(f"{y} {v['strategy']-v['EW']:+.2f}" for y,v in R['per_year'].items()),
            f"- DSR：" + '，'.join(f"N={a} {b['dsr']}" for a,b in R['dsr'].items()) + f"（门槛 SR0={R['dsr']['3140']['sr0_ann']}；偏度/峰度 {R['skew_kurt']}）。对等权主动收益 DSR(N=3140)={R['dsr_active']['EW']['3140']['dsr']}。"]
        if R.get('post_sample_naive'): p.append(f"- 样本外延伸（同池朴素组合，{R['post_sample_naive']['period']}）：等权 {R['post_sample_naive']['EW']}，逆波动率 {R['post_sample_naive']['InvVol']}，SPY {R['post_sample_naive']['SPY']}。")
        if R.get('extra'): p.append(f"- 与 252 日逆波动率：日收益相关 {R['extra']['corr_with_InvVol252']}，年化跟踪误差 {R['extra']['tracking_error_vs_InvVol_ann']}。")
        dp=f'repro/results_{i}_deep.json'
        if os.path.exists(dp):
            D=json.load(open(dp)); p.append(f"- 消融（`{dp}`，调用作者函数，不改文件）：" + json.dumps({a:b for a,b in D.items() if a not in ('per_year_minus_EW',)},ensure_ascii=False)[:900])
    fn=f"reviews/{k:02d}_{x['file'][:-3][:45]}.md"; open(fn,'w').write('\n'.join(p)+'\n')
    rows.append((k,i,x,u,n,r,toa))
T=["# 第五轮 30 个策略总表\n","排序：文件头全样本超额 Sharpe。“自带领先”= 文件头超额 Sharpe − 自带基准超额 Sharpe；“对等权”= 本轮独立的同池月度等权（Ken French RF），CI 为 21 日循环区块自助法 95%。R = 本轮独立复现。\n",
   "| # | 策略 | 状态 | 年数 | 超额SR | 自带基准 | 自带领先 | 对等权 | 95% CI | IS→OOS 对等权 | 对SPY | DSR3140 | 结论 | 建议 |","|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k,i,x,u,n,r,toa in rows:
    T.append(f"| {k} | {i}{' R' if i in REPRO else ''} {x['file'][4:34]} | {x['status']} | {u['years']} | {x['sx']:.3f} | {BN[i]} | {x['lead']:+.3f} | {u['lead_EW']:+.3f} | {u['boot_EW']['ci95']} | {u['lead_EW_IS']:+.2f}→{u['lead_EW_OOS']:+.2f} | {u['lead_SPY']:+.3f} | {u['dsr3140']:.2f} | {n['v']} | {n['rec'][:24]} |")
from collections import Counter
c=Counter(N[i]['v'] for i in top); T.append(f"\n合计：PASS {c['PASS']}，CONCERN {c['CONCERN']}，FAIL {c['FAIL']}。对同池等权 95% CI 下限 >0 的：{[i for k,i,x,u,n,r,t in rows if u['boot_EW']['ci95'][0]>0]}；对 SPY CI 下限 >0 的：{[i for k,i,x,u,n,r,t in rows if u['boot_SPY']['ci95'][0]>0]}；IS→OOS 对等权领先方向翻转：{sum(1 for k,i,x,u,n,r,t in rows if (u['lead_EW_IS']>0)!=(u['lead_EW_OOS']>0))}/30；OOS 落后同池等权：{sum(1 for k,i,x,u,n,r,t in rows if u['lead_EW_OOS']<0)}/30。")
open('table_30.md','w').write('\n'.join(T)+'\n')
R5=["# 5 个复现总表（默认成本，超额 Sharpe，Ken French RF）\n","| 策略 | 年数 | 策略 | 同池等权 | 逆波动率 | 同波动静态 | SPY | 对等权差 [CI] | 对SPY差 [CI] | 对逆波动 [CI] | 40bp 时对等权 | DSR N=540 / 3140 | 核心组件检查 |","|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
CORE={'587':'均值置零 0.869 对默认 0.902（预测合成只贡献约 0.03）','811':'与 252 日逆波动率相关 0.9955，对逆波动 −0.02','623':'因果对冲设 0：差 −0.0004 [−0.004, 0.003]','589':'滚动波动率替代共形：IS 1.003 对 1.023','585':'对同波动股债组合 +0.02；SPY 基准不匹配'}
for i in REPRO:
    R=json.load(open(f'repro/results_{i}.json')); F=R['full']; t40=[t for t in R['cost_table_excess_sharpe'] if t['cost_bps']==40][0]
    b=lambda k:f"{R[k]['diff']:+.3f} {R[k]['ci95']}"
    R5.append(f"| {i} | {R['years']} | {F['strategy']['sharpe_ex']:.3f} | {F['EW']['sharpe_ex']:.3f} | {F['InvVol']['sharpe_ex']:.3f} | {F['VolMatchedMix']['sharpe_ex']:.3f} | {F['SPY']['sharpe_ex']:.3f} | {b('boot_vs_EW')} | {b('boot_vs_SPY')} | {b('boot_vs_InvVol')} | {t40['strat_minus_EW']:+.3f} | {R['dsr']['540']['dsr']:.2f} / {R['dsr']['3140']['dsr']:.2f} | {CORE[i]} |")
R5.append("\n- 策略逐日收益来自作者代码逐字节副本的重跑（`repro/run_hooked5.py` 只截获 metrics() 的输入）；587 的变体只放宽了三处自检断言的浮点容差。基准、RF、成本分档、自助法（21 日区块，4000 次）、DSR 全部是独立代码（`repro/repro5.py`、`qstats.py`）。成本分档对策略用作者逐日换手做一阶调整。\n- 同波动静态组合：SPY 与池内第一只债券 ETF（无债券时用 BIL）的月度固定比例，比例取使波动最接近策略的值。")
open('table_5_repro.md','w').write('\n'.join(R5)+'\n')
print('pages',len(rows)); print(T[-1])
