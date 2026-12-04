# quant_redo：“重做量化项目”的评估框架（可直接交给别的 AI 接手）

> **暂缓说明：** prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。文中所列哈希原样保留、未改动。

> **作者自审（Author self-review）：** 本文件由写作者本人产出并自行检查，没有独立第三方审查；其中任何结果的状态一律为 PENDING。

> **状态词说明：** qredo 的 NO_EVIDENCE/INTERIM/EVIDENCE 与 gate PASS/FAIL 是评估工具输出，不是策略状态；策略状态只有 PENDING/INVALID。


把 `../quant_review2/redo_plan.md` 和 `../quant_review3/`、`../quant_review4/` 的结论落实成可运行的工具：**事前登记 → 试验账本 → 三段样本（锁箱只开一次）→ 四层基准 → 多重检验 → 成本压力 → 统一状态**。
写于 2026-12-04 18:30–19:10（Europe/Oslo），Grok Bot 执行子任务。只写了本目录；没有改任何 git 仓库，没有 push，没有发消息；只用公开免费数据（Yahoo 缓存、Ken French RF）；没有持仓、密钥、券商或下单代码，包里也没有任何下单/订单接口。

## 1. 一句话结论

- 框架能工作：在合成数据上，**零技能策略 0 次拿到 EVIDENCE**，真有技能的策略能通过全部闸门（第 6 节有校准表）。
- 回放 1130、924、1016：**三个都是 `NO_EVIDENCE`**，各自都挂在 G1、G2、G3、G5 四道闸门上。就算闸门全过，锁箱也只有 1.3–2.5 年；目标 Sharpe 0.5 需要 10.8 年，所以本来也确认不了。
- 新实现和第三、四轮审阅的数字逐位一致（超额 Sharpe、对等权差、对 SPY 差到小数点后 4 位；自助法 CI 相差 ≤0.014，只是随机数不同）。

## 2. 文件清单

| 路径 | 内容 |
|---|---|
| `README.md` | 本文件 |
| `qredo/` | 评估包（只依赖 numpy + pandas，单进程） |
| `qredo/stats.py` | 正态分布函数、超额 Sharpe、偏度/峰度、Sharpe 标准误（非正态）、PSR、**DSR**、期望最大 Sharpe、MinTRL、所需年数（含功效）、**Bonferroni / Holm / BH** |
| `qredo/bootstrap.py` | 循环区块自助法和平稳自助法，Sharpe CI，**配对的 Sharpe 差 CI**，**White Reality Check 与 Hansen SPA**（c/l/u 三种重心化） |
| `qredo/pbo.py` | CSCV 的回测过拟合概率 **PBO**、退化斜率、样本外亏损概率 |
| `qredo/engine.py` | 批量 long-only 组合引擎（基准和安慰剂共用）：上一交易日收盘决策、当日开盘成交、按成交额单边收费、现金按 RF 计息；**不可能前视**（provider 只拿得到 t 之前的收盘价，有测试） |
| `qredo/data.py` | 冻结快照加载：校验 `SNAPSHOT.sha256`，任何字节变动都会拒绝运行；RF 统一用 Ken French，之后用 BIL 衔接 |
| `qredo/prereg.py` | 事前登记解析和校验（参数必须是固定值、宇宙必须按时点、基准和 gating 写死、三段日期、成本 2×/4×、安慰剂 ≥200） |
| `qredo/ledger.py` | 试验账本：只能追加，**哈希链**防篡改，N = 全表 `n_trials` 之和，检查锁箱是否开过两次，提供跨试验 Sharpe 方差和已知 p 值 |
| `qredo/workflow.py`、`cli.py`、`__main__.py` | register / log / open-lockbox / evaluate / power / ledger-check |
| `qredo/evaluate.py` | 端到端评估、闸门 G1–G7、状态判定 |
| `qredo/report.py` | 单页 Markdown 报告，首页汇总表**按 DSR 排序** |
| `qredo/synth.py` | 已知技能的合成市场和策略（测试与校准用） |
| `templates/prereg_template.md` | **事前登记模板**（中文说明 + 机器可读 JSON） |
| `templates/trials_template.csv`、`templates/trials_FIELDS.md` | **试验账本模板**和字段说明 |
| `tests/` | pytest：47 个测试（统计、自助法、PBO、RC/SPA、引擎、账本、登记、CLI、端到端） |
| `tests_result.txt` | 最近一次完整测试输出 |
| `data/` | 冻结快照：Yahoo 复权收盘/开盘（第三、四轮快照合并，50 个代码，2004-01-02 至 2026-11-30；两份重叠部分最大相对差 2.2e-6），Ken French 日度因子和 RF，`SNAPSHOT.sha256`，`merge_notes.json` |
| `examples/extract_series.py` | 从第三、四轮的 `caps.pkl` 导出作者逐日收益和换手（只读） |
| `examples/series/{1130,924,1016}_daily.csv` | 三个策略的逐日 ret / turnover / author_bench_ret；`extract_meta.json` 记录导出序列与作者标题 Sharpe 一致（差 ≤2e-16） |
| `examples/run_retro.py` | **端到端回放示例** |
| `examples/retro/` | 回放的登记文件 `prereg_RETRO-*.md`、账本 `trials_retro.csv`、`report_<id>.{md,json}`、`SUMMARY.md`、`summary.json`（族级 RC/SPA、与旧审阅的一致性核对） |
| `examples/calibration.py`、`examples/calibration/calibration.{md,json}` | 闸门的显著性水平和功效（合成数据） |
| `examples/power_table.py`、`examples/power_table.md` | 所需年数表（功效 50% 和 80%）和零技能期望最大 Sharpe |
| `pytest.ini` | 测试临时目录放在本目录的 `.pytest_tmp`（根盘 inode 紧，不写 /tmp） |

## 3. 环境

```bash
cd /workspace/handover/quant_redo
python3 -m venv --system-site-packages .venv && .venv/bin/pip install pytest   # .venv 可随时重建
.venv/bin/python -m pytest -q                 # 约 1.5 分钟
.venv/bin/python examples/run_retro.py        # 约 15 秒，峰值 158 MB
.venv/bin/python examples/calibration.py      # 约 7 分钟
```
系统 Python 3.13 自带 numpy 2.5 / pandas 3.0，就够用了，不需要 scipy。`examples/extract_series.py` 要用 `python3`（pandas 3.1，只有它能读 caps.pkl）运行，只读使用。

## 4. 接手步骤（给下一个 AI）

1. 先读 `../quant_review2/redo_plan.md`、`../quant_review4/README.md`、本 README 和 `examples/retro/SUMMARY.md`。
2. 建正式账本：复制 `templates/trials_template.csv` 为 `trials.csv`，第一行回填历史试验：
   `kind=backfill, n_trials=3140`（197 个 strategies + 2943 组 pending 参数）。之后只用 CLI 追加，**不要手改**。
3. 选 3–5 个有强先验的假设（例如多资产趋势、简单价值/动量），每个复制 `templates/prereg_template.md` 填写。宇宙要用机械规则，`params` 填固定值，锁箱 ≥5 年或用登记日之后的前向数据。目标 Sharpe 要现实（先看 `examples/power_table.md`）。
4. `python -m qredo register --prereg prereg/H-xxx.md --ledger trials.csv`
5. 设计段：每跑一次 `python -m qredo log ... --segment design --sharpe .. --p ..`（失败、放弃的也要记）。有参数网格就导出 T×N 日收益，评估时用 `--grid` 算 PBO。
6. 验证段：只验证少数候选，每个记一次 `--segment validation`。
7. 锁箱：每个族只能做一次。`python -m qredo open-lockbox --prereg .. --ledger .. --trial LB-xxx --snapshot data`，再
   `python -m qredo evaluate --prereg .. --ledger .. --trial LB-xxx --returns ret.csv --snapshot data --lockbox --out reports/`。
   收益 CSV 的列：`date, ret`（日简单收益，已扣 `series_cost_bps`），`turnover`（当日成交额 / 组合价值，没有这一列成本闸门直接判失败），可另给 `--weights`（调仓日 × 代码的目标权重，有了它安慰剂会改用打乱策略自己的权重）。
8. 不带 `--lockbox` 时评估只看设计段加验证段，状态最多是 `INTERIM`，锁箱数据完全不读。
9. 发布：不管结果好坏，都要发布报告和 `report.summary_table`（按 DSR 排序）。
10. 对仓库的任何写入（prereg/、trials.csv、报告）仍要走用户批准和 Gatekeeper 清关。STAGE_HOLD / HOLD_WRITERS 不受本框架影响。

## 5. 闸门和状态

全部在 1× 成本下计算，G5 在 2× 成本下重算 G1–G4。N = 账本 N（回放示例是 3143）。

| 闸门 | 通过条件 |
|---|---|
| G1 Bonferroni | 超额 Sharpe 的非正态修正 z ≥ Φ⁻¹(1−α/N)（N=3143 时是 4.16） |
| G2 DSR | DSR ≥ 0.95。偏度和峰度取真实日收益；跨试验方差在账本里 ≥20 个 Sharpe 时用实测值，否则用零技能理论方差 1/(T−1) |
| G3 自助法 | 对每个 gating 基准（默认 EW、SPY、SPY60_IEF40），配对循环区块自助法（块长 21，4000 次）的 95% CI 下限都 > 0 |
| G4 安慰剂 | 在 1000 个换手匹配的随机组合里分位 ≥ 95% |
| G5 2× 成本 | G1–G4 在 2× 成本下仍然通过（没有换手序列直接判失败） |
| G6 锁箱 | 锁箱超额 Sharpe > 0，锁箱里仍领先 EW（方向与设计段一致），且锁箱 Sharpe ≥ 0.5 × 设计段 |
| G7 PBO | 给了参数网格时 PBO < 0.2，否则不适用 |

另外还报告 BH q 值和 Holm 结果（账本里没有 p 值的试验按 p=1 处理，只会更保守），以及 N=1/68/540/3140 的 DSR 敏感性、4× 成本、相对 EW 的盈亏平衡成本、分段表（设计/验证/锁箱/发表后）、逐年表、功效（锁箱需要的年数，按 50% 和 80% 功效）。

状态从严到宽：`VOID`（登记文件被改过、账本哈希链断了、试验没记账）→ `NO_EVIDENCE`（有闸门失败）→ `INTERIM`（锁箱没开）→ `RETRO_PASS_NEEDS_FORWARD`（回放或锁箱已污染，即使全过也只能到这一级）→ `NOT_EVALUABLE_LOW_POWER`（全过，但锁箱太短）→ `EVIDENCE`。没有“降级”这个说法。

## 6. 测试结果（实际运行）

完整输出在 `tests_result.txt`。结果是 **47 passed**，覆盖这些检查：

- 统计：Φ⁻¹ 精度；`required_years` 复现 redo_plan §0 的表（0.4/N=1 是 17 年，0.6/68 是 28 年，0.8/540 是 22 年，1.0/540 是 14 年）。期望最大 Sharpe 和 Monte Carlo 相差 <6%。非正态 Sharpe 标准误（t5 分布）和 Monte Carlo 相差 <12%。在 20 个零技能试验里挑最好的那个，DSR ≥ 0.95 的比例 ≤5%。BH 和 Holm 复现 Benjamini–Hochberg (1995) 的 15 个 p 值例子（分别拒绝 4 个和 3 个）。
- 自助法：零差异时 95% CI 的覆盖率在 88–100% 之间；有自相关时区块 CI 明显比 iid 宽。RC/SPA 对纯噪声不显著，对真有技能的成员 p<0.01。PBO 对纯噪声在 0.3–0.7 之间，对真有技能的 <0.1。
- 引擎、账本、登记：无前视；现金按 RF 计息；成本一阶近似误差 <5e-5。模板能通过校验；区间参数、非按时点宇宙、没有被动 gating、日期顺序错、没写 2×/4×、安慰剂 <200 都会被拒。账本 N 计数正确，重复 id 和 backfill 以外的 n_trials>1 会被拒。改一行历史，哈希链就报错。锁箱开两次会被判为污染。快照被改过会拒绝运行。
- 端到端（合成，30 年）：
  - 技能 0.9 的策略拿到 `EVIDENCE`，同一个策略把目标设为 0.5 就变成 `NOT_EVALUABLE_LOW_POWER`。
  - 零技能策略是 `NO_EVIDENCE`，12 个零技能种子里 0 个 EVIDENCE。
  - 账本 N 从 3 变到 3143，G1 从通过变成失败，DSR 和 BH q 也随之变化。
  - 登记文件改过就是 `VOID`；锁箱不开是 `INTERIM`，锁箱数据不会读入；锁箱开第二次拿不到 EVIDENCE；回放最多到 `RETRO_PASS_NEEDS_FORWARD`；没有换手序列，G5 失败。
  - 成本档单调；打乱权重的安慰剂可用；过拟合的网格会触发 G7。

### 校准（`examples/calibration/calibration.md`，4 个合成市场 × 每个技能档多个种子，N=3，目标 SR 1.0）

| skill | runs | mean excess SR | mean diff vs EW | G1_bonferroni | G2_dsr | G3_bootstrap_vs_gating | G4_placebo | G5_all_at_2x_cost | G6_lockbox_consistent | G7_pbo | EVIDENCE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 40 | 0.28 | -0.12 | 0.33 | 0.12 | 0.00 | 0.03 | 0.00 | 0.00 | nan | 0.00 |
| 0.3 | 24 | 0.57 | 0.17 | 0.79 | 0.71 | 0.00 | 0.88 | 0.00 | 0.33 | nan | 0.00 |
| 0.6 | 24 | 0.87 | 0.46 | 1.00 | 1.00 | 0.42 | 1.00 | 0.38 | 0.71 | nan | 0.33 |
| 0.9 | 24 | 1.21 | 0.80 | 1.00 | 1.00 | 1.00 | 1.00 | 0.96 | 0.75 | nan | 0.71 |

runtime 421s. Pass rate = share of runs where the gate passed (G7 n/a: no grid supplied).

解读：零技能 40 次里 **0 次** EVIDENCE（G3 0/40，G4 1/40）。只看现金 Sharpe 的 G1 有 33% 会通过，这正是现金 Sharpe 会被 beta 撑高、必须要有基准层的原因。对 EW 真实领先约 0.46 时，30 年数据下功效只有 33%；领先约 0.8 时是 71%。门槛是有意定严的。


## 7. 回放示例：1130、924、1016（`examples/retro/`）

账本 N = 3143（回填 3140 + 3 个回放试验）。成本取作者默认（1130 是 5 bp、924 是 7 bp、1016 是 10 bp），目标 Sharpe 0.5，`retro=true`。锁箱取论文 arXiv 月份之后的数据（近似）。

| trial | 评估工具输出（非策略状态） | excess SR | vs EW [CI] | vs SPY [CI] | DSR(N) | placebo pct | 2× cost SR | breakeven bps | lockbox SR (yrs) | failed gates |
|---|---|---|---|---|---|---|---|---|---|---|
| RETRO-1016-full | NO_EVIDENCE | 0.964 | 0.200 [-0.072, 0.456] | 0.198 [-0.274, 0.640] | 0.611 (3143) | 100 | 0.940 | 104 | 1.548 (1.7) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |
| RETRO-924-full | NO_EVIDENCE | 0.777 | 0.121 [-0.273, 0.535] | -0.007 [-0.531, 0.489] | 0.361 (3143) | 99 | 0.753 | 47 | 1.785 (1.3) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |
| RETRO-1130-full | NO_EVIDENCE | 0.743 | 0.214 [0.058, 0.375] | -0.071 [-0.426, 0.261] | 0.219 (3143) | 98 | 0.724 | 71 | 1.699 (2.5) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |

Family Reality Check / SPA (each vs own pool EW, 2012-01-03–2025-12-31): RC p=0.056, SPA_c p=0.115, best=924 (3.40%/yr mean active return)


要点：
- **1130**：是唯一对同池等权显著领先的（+0.214，CI [0.058, 0.375]，2× 成本下 [0.041, 0.359]）。但它对 22 日逆波动率这个朴素替代只多 +0.012（CI [−0.073, 0.095]），对 SPY 是 −0.071，对 60/40 是 −0.087。超额 Sharpe 的 z 是 2.73，Bonferroni 门槛是 4.16，DSR 0.22。所以它的“领先”是逆波动率效应，跟深度学习模型无关，这和第四轮的结论一致。
- **924**：对 EW +0.121（CI [−0.27, 0.53]），对 SPY −0.007，DSR 0.36，盈亏平衡成本 47 bp。
- **1016**：DSR 最高（0.61），对 EW +0.200（CI [−0.07, 0.46]），对 SPY +0.198（CI [−0.27, 0.64]），成本到 104 bp 才和 EW 打平，发表后 1.7 年是 1.55 对 EW 1.32。它仍然是最值得做前瞻登记的一个，但锁箱 1.7 年，离目标 0.5 需要的 10.8 年差得很远。
- 三个的随机安慰剂分位都是 97–99.6%，也就是说比“随机配权”好。可安慰剂比同池等权还弱（1130 的安慰剂中位数 0.475，EW 是 0.529），所以 G4 对这类风险平价、低波动倾向的策略区分度不高，真正把关的是 G3 和朴素替代。
- 族级 Reality Check / SPA（三个各自对自己的 EW，2012–2025 共同区间）：RC p=0.056，SPA_c p=0.115，族整体不显著。
- 一致性核对：超额 Sharpe 0.7432 / 0.7774 / 0.9645，对 EW 差 0.2138 / 0.1214 / 0.2001，对 SPY 差 −0.0714 / −0.0072 / 0.1976，和第三、四轮逐位相同。

## 8. 设计选择和已知局限（接手前务必读）

1. **安慰剂偏弱**：只有收益序列时，用的是换手匹配的 Dirichlet 随机 long-only 权重。随机权重天然比等权差，所以“系统性低波动倾向”就能过 G4。有目标权重时请一定提供 `--weights`，安慰剂会改用打乱策略自己调仓日期的版本，保留权重分布、去掉择时。多空和杠杆策略的安慰剂还没有实现。
2. **Reality Check / SPA 比的是平均收益差**，不是 Sharpe 差。波动更高的策略会显得占优（例如 924）。只能作为族级补充，单策略的判断看 G3。
3. **成本是一阶近似**：r_k = r + 换手 × (登记成本 − k)/1e4（测试里误差 <5e-5/日），不是重新模拟成交。借券费、容量约束没有建模，登记文件里有 `borrow_bps_ann` 字段，但评估器还没用。
4. **DSR 和 Bonferroni 假设试验相互独立**。库里的试验高度相关，有效 N 会更小，所以 N=3140 偏保守。账本里有 ≥20 个 Sharpe 后，会改用实测的跨试验方差。DSR 敏感性同时报告 N=1/68/540/3140。
5. **按时点数据**：框架只能检查登记文件里有没有声明 `point_in_time: true`，没法验证数据本身。回放示例用的是作者事后挑的 ETF 名单（在 prereg 文字里注明了），所以结论只是“回放”。
6. **锁箱只开一次是靠账本加哈希链强制的**，前提是大家都用 CLI。一个人要是绕开工具直接看数据，工具是发现不了的。所以前向数据（登记日之后）才是最干净的锁箱。
7. 自助法 CI 用的是百分位法（和第三、四轮一致，便于对照）。p 值是中心化后的单边 p。没有实现 Ledoit–Wolf 学生化版本，如果要更精确的检验可以加上。
8. 回放的发表日期按 arXiv 编号月份近似：1130 取 2023-07-01，924 取 2024-09-01；1016 取第三轮用过的 2024-05-01。
9. 计算量：回放峰值常驻内存 158 MB，单进程。合成测试的 30 年数据每次评估约 3.5 秒。
