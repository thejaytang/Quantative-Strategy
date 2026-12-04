import json,os,sys
sys.path.insert(0,'scripts'); from notes_manual import N
M={m['dir'].split('_')[0]:m for m in json.load(open('metrics_top30.json'))}
X={k.split('_')[0]:v for k,v in json.load(open('mech_top30.json')).items()}
REPRO={'1077','1016','1110','1092','573'}
f=lambda v,n=3:'—' if v is None else f'{v:.{n}f}'
rows=[]
for rank,(d) in enumerate(json.load(open('top30.json')),1):
    id=d.split('_')[0]; m=M[id]; x=X[id]; n=N[id]
    p=[f"# {d}\n",f"- 排名：pending 中按文件头全样本 Sharpe（原始）排第 {rank}（已排除 catalog 已覆盖的 30 个同名策略）。",
       f"- 结论：**{n['verdict']}**（实现层 {n['impl']}）。建议：**{n['rec']}**。",f"- 一句话：{n['line']}\n",
       "## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）\n",
       "| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |","|---|---|---|---|---|---|---|---|---|---|---|---|",
       f"| 值 | {f(m['sr'])} | {f(m['sx'])} | {f(m['b_sx'])} | {f(m['lead_x'])} | {f(m['is_sx'])} | {f(m['oos_sx'])} | {f(m['b_oos_sx'])} | {f(m['vol'])} | {f(m['cagr'])} | {f(m['mdd'])} | {m['start']}–{m['end']}（{m['years']} 年） |\n",
       f"基准：{m['bname'] or '见日志'}。参数组：{m['params']}。原始−超额：{f(m['raw_minus_ex'])}。\n",
       "## 机械检查\n",
       f"- 日志存在 {x['log_exists']}；日志 sha256 与 backtest_results 一致 {x.get('log_sha_ok')}；RESULTS_JSON 与日志一致 {x.get('json_match')}；仓库 strategy.py 与运行目录副本逐字节相同 {x['code_same_as_invsys']}。",
       f"- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 均只用于记录抓取时间）：{len(x['neg_shift'])} / {len([l for l in x['bfill'] if 'bounded' not in l[1]])} / {len(x['center'])} / {len(x['today'])} 处。",
       f"- 审查：{'只有作者自审（REVIEW_codex_self.md）' if x['self_review'] else '无任何审查文件'}；README 写明“无独立非作者审查”。论文 arXiv {x['arxiv'][0] if x['arxiv'] else '—'}。\n",
       "## 人工审阅\n",
       f"1. **前视泄漏**：{n['la']}",f"2. **幸存者偏差 / 事后选池**：{n['uni']}",f"3. **基准是否合适**：{n['bench']}",f"4. **无风险利率口径**：{n['rf']}",
       f"5. **成本假设**：{n['cost']}",f"6. **样本长度**：{n['sample']}",f"7. **参数是否被调过**：{n['params']}",
       f"8. **声明数字与代码是否对得上**："+("对得上。我在 `repo_copy/` 里用逐字节副本重跑了作者代码（作者缓存和 2026-12-04 新下载的 Yahoo 数据各一次），全部 IS/OOS/FULL 数字与文件头一致（最大差 ≤4e-6）。" if id in REPRO else "日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。")]
    if n['extra']: p.append(f"9. **其他**：{n['extra']}")
    if id in REPRO:
        r=json.load(open(f'repro/results_{id}.json'))
        p+=["\n## 独立复现（`repro/results_%s.json`）\n"%id,
            "| 组合（默认成本） | 超额 Sharpe（Ken French RF） | CAGR | MDD |","|---|---|---|---|"]
        for k,v in r['full'].items(): p.append(f"| {k} | {v['sharpe_ex']:.3f} | {v['cagr']:.1%} | {v['mdd']:.1%} |")
        p+=["",f"- 对同池等权：差 {r['boot_vs_EW']['diff']:+.3f}，95% CI {r['boot_vs_EW']['ci95']}，单边 p={r['boot_vs_EW']['p_one_sided']}；对 SPY：差 {r['boot_vs_SPY']['diff']:+.3f}，CI {r['boot_vs_SPY']['ci95']}。"]
        if 'boot_vs_InvVol60' in r: p.append(f"- 对 60 日逆波动率：差 {r['boot_vs_InvVol60']['diff']:+.3f}，CI {r['boot_vs_InvVol60']['ci95']}。")
        p.append(f"- IS：{r['IS']}；OOS：{r['OOS']}。")
        p.append("- 成本分档（单边，策略用作者自己的逐日换手做一阶调整，基准用我的引擎重跑）："+"；".join(f"{t['cost_bps']}bp 策略 {t['strategy']:.3f}/等权 {t['EW']:.3f}" for t in r['cost_table_excess_sharpe']))
        if 'placebo_random_k' in r: q=r['placebo_random_k']; p.append(f"- 随机每月选 {q['k']} 只（{q['draws']} 次）：中位数 {q['median']}，p5 {q['p5']}，p95 {q['p95']}；策略位于第 {q['strategy_percentile']} 百分位。")
        p.append(f"- DSR：N=68 {r['dsr']['68']['dsr']}，N=540 {r['dsr']['540']['dsr']}，N=1000 {r['dsr']['1000']['dsr']}（偏度/峰度 {r['skew_kurt']}）。")
        if 'post_publication' in r: p.append((f"- 论文 {r['post_publication']['pub'][:7]} 公开后 {r['post_publication'].get('days','—')} 个交易日：策略 {r['post_publication'].get('strategy','—')}，等权 {r['post_publication'].get('EW','—')}，SPY {r['post_publication'].get('SPY','—')}。" if 'days' in r['post_publication'] else '- 论文发表晚于回测终点，没有发表后样本。'))
    open(f"reviews/{rank:02d}_{d}.md",'w').write('\n'.join(p)+'\n')
    rows.append((rank,id,d,m,n))
json.dump([(a,b,c) for a,b,c,_,_ in rows],open('notes/order.json','w'))
# table_30
t=["# 30 个 pending 策略审阅总表\n","排序：文件头全样本原始 Sharpe。“领先”= 策略超额 Sharpe − 文件自带基准超额 Sharpe。R = 本轮独立复现。\n",
   "| # | 策略 | 原始 SR | 超额 SR | 基准超额 | 领先 | OOS 领先 | 年数 | 参数 | 选池 | 结论 | 建议 | 一句话 |","|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for rank,id,d,m,n in rows:
    pool='个股' if any(s in n['uni'] for s in ['个股','超大盘','赢家','道指','只股','存续的个股']) else 'ETF'
    t.append(f"| {rank} | [{id}](reviews/{rank:02d}_{d}.md){' R' if id in REPRO else ''} | {f(m['sr'],2)} | {f(m['sx'],2)} | {f(m['b_sx'],2)} | {f(m['lead_x'],3)} | {f(m['oos_lead_x'],3)} | {m['years']} | {m['params']} | {pool} | {n['verdict']} | {n['rec']} | {n['line']} |")
open('table_30.md','w').write('\n'.join(t)+'\n')
from collections import Counter
print(Counter(n['verdict'] for *_,n in rows), Counter(n['rec'].split('（')[0] for *_,n in rows))
