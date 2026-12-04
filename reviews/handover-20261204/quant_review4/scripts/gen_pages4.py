"""Round 4 page generator (adapted from ../quant_review3/scripts/gen_pages.py)."""
import json,os,sys
sys.path.insert(0,'scripts'); from notes_manual4 import N
M={m['dir'].split('_')[0]:m for m in json.load(open('metrics_top30.json'))}
X={k.split('_')[0]:v for k,v in json.load(open('mech_top30.json')).items()}
REPRO=['1130','651','1107','924','841']; CARRY={'1130','651','1107'}
f=lambda v,n=3:'—' if v is None else f'{v:.{n}f}'
fs=lambda v:'—' if v is None else f'{v:+.3f}'
rows=[]
BT=dict(zip('1130 651 1107 1036 1091 924 841 1020 748 556 1145 1133 600 844 688 927 558 775 962 641 1144 642 984 1001 740 864 972 1031 936 1105'.split(),
 ['同池等权（周）','作者消融（单尺度最小方差）','SPY','同池等权','510300.SS','同池等权','同池等权','SPY','同池等权','XLE','SPY','XLF','SPY','滚动等分执行','SPY','同池等权','同池等权','同池等权','作者消融（单期均值–方差）','同池等权','SPY','同池等权','同池等权','CPPI','SPY','SPY','同池等权','同池季度等权','同池等权','同池等权']))
for rank,d in enumerate(json.load(open('top30.json')),1):
    id=d.split('_')[0]; m=M[id]; x=X[id]; n=N[id]
    sel='第三轮点名补审（超额领先排名靠前但原始 Sharpe 未进第三轮前 30）' if id in CARRY else f'剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选'
    p=[f"# {d}\n",f"- 选样：{sel}；本轮序号 {rank}。",
       f"- 结论：**{n['verdict']}**（实现层 {n['impl']}）。建议：**{n['rec']}**。",f"- 一句话：{n['line']}\n",
       "## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）\n",
       "| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |","|---|---|---|---|---|---|---|---|---|---|---|---|---|",
       f"| 值 | {f(m['sr'])} | {f(m['sx'])} | {f(m['b_sx'])} | {f(m['lead_x'])} | {f(m['is_sx'])} | {f(m['oos_sx'])} | {f(m.get('b_is_sx'))} | {f(m['b_oos_sx'])} | {f(m['vol'])} | {f(m['cagr'])} | {f(m['mdd'])} | {m['start']}–{m['end']}（{m['years']} 年） |\n",
       f"基准：{BT[id]}（日志字段：{m['bname'] or '无'}）。{'基准 IS/OOS 数字由本轮重跑作者代码得出，作者日志没有打印。' if id=='1130' else ''}参数组：{m['params']}。原始−超额：{f(m['raw_minus_ex'])}。换手字段（作者口径）：{f(m['to'])}。\n",
       "## 机械检查\n",
       f"- 日志存在 {x['log_exists']}；日志 sha256 与 backtest_results 一致 {x.get('log_sha_ok')}；RESULTS_JSON 与日志一致 {x.get('json_match')}；仓库 strategy.py 与运行目录副本逐字节相同 {x['code_same_as_invsys']}。",
       f"- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：{len(x['neg_shift'])} / {len([l for l in x['bfill'] if 'bounded' not in l[1]])} / {len(x['center'])} / {len(x['today'])} 处。",
       f"- 审查：{'只有作者自审（REVIEW_codex_self.md）' if x['self_review'] else '无任何审查文件'}；README 写明“无独立非作者审查”。论文 arXiv {x['arxiv'][0] if x['arxiv'] else '—'}。\n",
       "## 人工审阅\n",
       f"1. **前视泄漏**：{n['la']}",f"2. **幸存者偏差 / 事后选池**：{n['uni']}",f"3. **基准是否合适**：{n['bench']}",f"4. **无风险利率口径**：{n['rf']}",
       f"5. **成本假设**：{n['cost']}",f"6. **样本长度 / IS–OOS**：{n['sample']}",f"7. **参数是否被调过**：{n['params']}",
       f"8. **声明数字与代码是否对得上**："+("对得上。我在 `repo_copy/` 里用逐字节副本重跑了作者代码（作者缓存和 2026-12-04 新下载的 Yahoo 数据各一次），IS/OOS/FULL 的 Sharpe、超额 Sharpe、CAGR、MDD 与文件头逐位一致（最大差 0）。" if id in REPRO else "日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。")]
    if n['extra']: p.append(f"9. **其他**：{n['extra']}")
    if id in REPRO:
        r=json.load(open(f'repro/results_{id}.json'))
        p+=["\n## 独立复现（`repro/results_%s.json`）\n"%id,
            "| 组合（默认成本） | 超额 Sharpe（Ken French RF） | CAGR | 波动 | MDD |","|---|---|---|---|---|"]
        for k,v in r['full'].items(): p.append(f"| {k} | {v['sharpe_ex']:.3f} | {v['cagr']:.1%} | {v['vol']:.1%} | {v['mdd']:.1%} |")
        p+=["",f"- 对同池等权：差 {r['boot_vs_EW']['diff']:+.3f}，95% CI {r['boot_vs_EW']['ci95']}，单边 p={r['boot_vs_EW']['p_one_sided']}；对 SPY：差 {r['boot_vs_SPY']['diff']:+.3f}，CI {r['boot_vs_SPY']['ci95']}。"]
        for k,lab in [('boot_vs_InvVol','对逆波动率（回看 %s 日）'%({'1130':22,'651':125}.get(id,60))),('boot_vs_VolMatchedMix','对同波动 SPY/SHY 静态混合（SPY 权重 %s）'%r.get('volmatched_static_weight')),('boot_vs_author_bench','对作者自带基准（作者代码的逐日序列）')]:
            if k in r: p.append(f"- {lab}：差 {r[k]['diff']:+.3f}，CI {r[k]['ci95']}，p={r[k]['p_one_sided']}。")
        p.append(f"- IS：{r['IS']}；OOS：{r['OOS']}。")
        p.append("- 成本分档（单边；策略用作者自己的逐日换手做一阶调整，等权用我的引擎重跑）："+"；".join(f"{t['cost_bps']}bp 策略 {t['strategy']:.3f}/等权 {t['EW']:.3f}" for t in r['cost_table_excess_sharpe']))
        sd=r['start_date_sensitivity']; p.append("- 起点敏感性（去掉前 6/12/24 个月，策略 vs 等权 vs SPY）："+"；".join(f"{k} {v['strategy']:.3f}/{v['EW']:.3f}/{v['SPY']:.3f}" for k,v in sd.items()))
        p.append("- 逐年（策略−等权，超额 Sharpe）："+"，".join(f"{y} {v['strategy']-v['EW']:+.2f}" for y,v in r['per_year'].items()))
        p.append(f"- DSR（策略超额收益）：N=68 {r['dsr']['68']['dsr']}，N=540 {r['dsr']['540']['dsr']}，N=1000 {r['dsr']['1000']['dsr']}，**N=3140 {r['dsr']['3140']['dsr']}**（门槛 SR0={r['dsr']['3140']['sr0_ann']}；偏度/峰度 {r['skew_kurt']}）。对等权的主动收益 DSR(N=3140)={r['dsr_active']['EW']['3140']['dsr']}。")
    open(f"reviews/{rank:02d}_{d}.md",'w').write('\n'.join(p)+'\n')
    rows.append((rank,id,d,m,n))
json.dump([(a,b,c) for a,b,c,_,_ in rows],open('notes/order.json','w'))
t=["# 第四轮 30 个 pending 策略审阅总表\n","排序：1–3 是第三轮点名补审的 1130、651、1107；4–30 是剩余 pending 按“超额 Sharpe − 自带基准超额 Sharpe”（领先）从高到低。“领先”取自文件头；R = 本轮独立复现；复现后的对同池等权差见最后一列或 `table_5_repro.md`。\n",
   "| # | 策略 | 原始 SR | 超额 SR | 基准超额 | 领先 | IS 领先 | OOS 领先 | 年数 | 参数 | 基准类型 | 结论 | 建议 | 一句话 |","|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for rank,id,d,m,n in rows:
    bt=BT[id]
    t.append(f"| {rank} | [{id}](reviews/{rank:02d}_{d}.md){' R' if id in REPRO else ''} | {f(m['sr'],2)} | {f(m['sx'],2)} | {f(m['b_sx'],2)} | {f(m['lead_x'],3)} | {f(m.get('is_lead_x'),3)} | {f(m['oos_lead_x'],3)} | {m['years']} | {m['params']} | {bt} | {n['verdict']} | {n['rec']} | {n['line']} |")
open('table_30.md','w').write('\n'.join(t)+'\n')
from collections import Counter
print(Counter(n['verdict'] for *_,n in rows), Counter(n['rec'].split('（')[0] for *_,n in rows))
