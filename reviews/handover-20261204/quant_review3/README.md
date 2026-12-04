# 量化仓库独立审阅 · 第三轮（pending 目录 Top 30 + 5 个复现）

- 时间：2026-12-04 17:45–18:05（Europe/Oslo）。审阅人：Grok Bot（执行子任务）。承接 `../quant_review/`（197 个 strategies 机械筛查 + 16 个深审）和 `../quant_review2/`（4 个复现 + 68 个多重检验）。
- 约束：只读 `/workspace/quant_repo_staging/Quantative-Strategy`（结束时 `git status` 为空）；只写本目录；只用公开免费数据（Yahoo 日线、Ken French 日度 RF）；没有持仓、密钥、券商或下单代码；没有 git 写操作、没有 push、没有发消息；单进程，实测峰值常驻内存约 165 MB（作者代码运行时另设 `ulimit -v 2.5GB` 作保护）。
- 选样：343 个 `pending/` 目录全部解析 RESULTS_JSON，排除与 catalog 同名的 30 个（同一论文已在 strategies/ 里审过），剩下 313 个按文件头全样本 Sharpe（原始，即作者标题数字）取前 30。按“超额 Sharpe 领先自带基准”排序的前 10 里有 6 个也在这 30 个里；不在的是 1130（领先 0.215，全库最高）、475（0.184，与 catalog 同名已排除）、651（0.159）、1107（0.118），它们的原始 Sharpe 不进前 30，**建议下一轮补审 1130、651、1107**。
- 复现选 5 个“声明最强”的：超额 Sharpe 最高或领先基准最多、且不是现金伪影的 1077、1016、1110、1092、573。

## 5 条最重要的结论

1. **30 个里 0 个 PASS、23 个 CONCERN、7 个 FAIL。** FAIL 是：618、619（原始 Sharpe 6.98 / 3.95 是“几乎全持现金 ÷ 极低波动”的伪影，超额口径落后 SPY 0.47 / 0.31）；573、571（作者自审已判 FAIL：用成交日收盘价反推成交量）；842（自审待修：成交价越界、分拆未建账，对同池只领先 0.04，OOS 为负）；1110、865（个股赢家池，对同池等权分别落后 0.24、0.23）。
2. **5 个复现的作者数字全部逐位复现**（作者缓存和今天新下载的 Yahoo 数据都一致，最大差 ≤4e-6），说明没有造假也没有数据漂移；**但对同池等权的差没有一个显著**：1077 +0.15（CI [−0.11, 0.42]）、1016 +0.20（[−0.07, 0.46]，p=0.07）、1092 +0.18（[−0.21, 0.56]）、1110 −0.24、573 −0.17。DSR 在 N=3140 时全部 <0.8。
3. **“跑赢 SPY”主要来自股票池，不是模型。** 1110 对 SPY +0.29，换成同 6 只（AAPL/MSFT/AMZN/NVDA/GOOGL/TSLA）每月等权就变成 −0.24，随机每月选 2 只的中位数都比策略好（策略在第 41 百分位）；573 对同 10 只等权落后 0.17。pending 里约 71 个目录内嵌 ≥3 只个股，基准大多是 SPY。
4. **论文核心组件经常没贡献，发表后也撑不住。** 作者自己的消融变体显示：1077 去掉 AR 波动预测更好（它本质是风险平价，对朴素 60 日逆波动率只多 0.06），1016 去掉区制模型更好。论文发表后的样本：1077 0.48 对等权 1.18；1110 1.43 对 1.65；573 −0.67 对 −0.26；只有 1016 仍领先（1.55 对 1.32，419 天）。
5. **全库层面：343 个 pending 里只有 70 个超额 Sharpe 领先自带基准，21 个领先 >0.1，4 个领先 >0.2**；96 个的原始 Sharpe 比超额高 0.15 以上（标题排序被现金收益扭曲）；176 个 OOS 低于 IS；自报参数共 2943 组，加 strategies 后库级试验数 N≈3140，零技能下 16 年样本的期望最大超额 Sharpe 约 0.89。前视处理整体规范（30 个都是收盘出信号、之后开盘成交，没有负向 shift、bfill），问题集中在研究设计和结论口径。

## 哪些值得继续、哪些应作废（只是建议，没有改任何文件）

- **继续（2 个）**：只建议做“事前登记 + 前瞻纸面跟踪”，不建议直接进 旧版已收录。
  - **1016**（CVaR，SPY/TLT/GLD/VNQ）：对同池等权 +0.20，成本到单边 40 bp 仍 +0.14，OOS 和发表后都领先。要先做消融：去掉区制部分，并检验“60% 单资产上限 + 最小 CVaR”这个更简单的版本。
  - **1092**（20 只 ETF 选 4 只）：高于全部 200 次随机选 4 只，对等权 +0.18，OOS 也领先；但对 SPY 只 +0.05，单边约 34 bp 时优势归零，需要真实成本模型。
- **复核（6 个）**：974（只有 2.7 年，需要用时点道指成分延长样本）、976（只对 SPY 比，补同池基准和成本分档）、739（基准风险只有策略一半，含 QQQ 赢家偏差）、872（风险只有基准一半，需要波动匹配基准）、925（IS 落后、OOS 领先，方向相反）、867（领先 0.10，IS/OOS 一致但都小）。复核的办法和 `../quant_review2/redo_plan.md` 相同。
- **作废（22 个）**：其余全部，包括 7 个 FAIL。理由分三类：落后或几乎等于自带基准（686、722、661、1024、1103、790、1010、1012、978、994、1003、781）；1077 本质是风险平价，对朴素逆波动率只多 0.06，OOS 和发表后都落后等权；个股池且没有同池基准（879、990）；FAIL（618、619、573、571、842、1110、865）。1024 是调仓规则研究，可以保留“与日历调仓无差别”这个结论。

## 汇总表

完整表（含基准、OOS 领先、样本年数、参数组、选池类型）见 `table_30.md`；5 个复现见 `table_5_repro.md`；共性缺陷见 `defects_ranking.md`。

排序：文件头全样本原始 Sharpe。“领先”= 策略超额 Sharpe − 文件自带基准超额 Sharpe。R = 本轮独立复现。

| # | 策略 | 原始 SR | 超额 SR | 基准超额 | 领先 | OOS 领先 | 年数 | 参数 | 选池 | 结论 | 建议 | 一句话 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [618](reviews/01_618_mixing_law_uncertainty_in_multivariate_n.md) | 6.98 | 0.21 | 0.68 | -0.470 | 0.126 | 6.4 | 4 | ETF | FAIL | 作废 | 原始 Sharpe 6.98 是持现金的伪影；超额 0.21 远落后 SPY 0.68。 |
| 2 | [619](reviews/02_619_mixing_law_uncertainty_in_multivariate_n.md) | 3.95 | 0.48 | 0.79 | -0.310 | — | 16.4 | 6 | ETF | FAIL | 作废 | 原始 Sharpe 3.95 是现金伪影；超额 0.48 落后 SPY 0.79。 |
| 3 | [573](reviews/03_573_certified_high_dimensional_wasserstein_r.md) R | 1.55 | 1.20 | 1.07 | 0.137 | 0.224 | 3.8 | 6 | 个股 | FAIL | 作废 | 自审 FAIL（成交日收盘定量）；复现落后同池等权 0.17。 |
| 4 | [1077](reviews/04_1077_research_on_financial_multi_asset_portfo.md) R | 1.40 | 1.13 | 0.97 | 0.161 | -0.034 | 16.0 | 5 | ETF | CONCERN | 作废 | 本质是风险平价；对朴素逆波动率只多 0.06，OOS 与发表后都落后等权。 |
| 5 | [842](reviews/05_842_machine_learning_based_stress_testing_fr.md) | 1.22 | 0.43 | 0.39 | 0.040 | 0.108 | 3.8 | 6 | ETF | FAIL | 作废 | 自审待修（成交价越界、分拆未建账）；对同池只领先 0.04，OOS 为负。 |
| 6 | [974](reviews/06_974_portfolio_optimization_with_relative_tai.md) | 1.16 | 0.82 | 0.62 | 0.197 | 1.395 | 2.7 | 8 | 个股 | CONCERN | 复核（延长样本后再说） | 2.7 年样本，IS 落后 DIA，领先全部来自 10 个月 OOS。 |
| 7 | [686](reviews/07_686_partial_information_in_a_mean_variance_p.md) | 1.13 | 0.98 | 0.99 | -0.016 | — | 16.0 | 8 | ETF | CONCERN | 作废 | 超额口径落后自带基准。 |
| 8 | [1016](reviews/08_1016_an_asymptotic_cvar_measure_of_risk_for_m.md) R | 1.12 | 0.98 | 0.78 | 0.203 | 0.162 | 16.0 | 7 | ETF | CONCERN | 继续（事前登记的前瞻检验） | 最值得继续：对等权 +0.20、成本不敏感、发表后仍领先；但未过多重检验，区制部分无贡献。 |
| 9 | [925](reviews/09_925_a_geometric_approach_to_asset_allocation.md) | 1.09 | 0.97 | 0.87 | 0.096 | 0.314 | 16.0 | 6 | ETF | CONCERN | 复核 | 全样本领先 <0.1，IS/OOS 方向相反。 |
| 10 | [879](reviews/10_879_low_turnover_rebalancing_for_sparse_inde.md) | 1.05 | 0.77 | 0.67 | 0.105 | 0.791 | 2.7 | 5 | 个股 | CONCERN | 作废 | 2.7 年、OOS 4.5 个月，基准用 SPY 而不是同池。 |
| 11 | [1103](reviews/11_1103_implementing_portfolio_risk_management_a.md) | 1.05 | 0.87 | 0.87 | 0.004 | -0.114 | 16.0 | 6 | ETF | CONCERN | 作废 | 领先 60/40 只有 0.004，OOS 落后。 |
| 12 | [722](reviews/12_722_worst_case_values_of_target_semi_varianc.md) | 1.04 | 0.89 | 0.94 | -0.049 | -0.212 | 15.0 | 7 | ETF | CONCERN | 作废 | 落后同池等权。 |
| 13 | [976](reviews/13_976_risk_aware_trading_portfolio_optimizatio.md) | 1.03 | 0.92 | 0.77 | 0.151 | 0.217 | 16.0 | 5 | ETF | CONCERN | 复核（换基准、做成本分档） | 只对 SPY 比；缺同池基准。 |
| 14 | [739](reviews/14_739_optimal_portfolio_under_ratio_type_perio.md) | 1.03 | 0.91 | 0.75 | 0.154 | — | 13.0 | 7 | 个股 | CONCERN | 复核 | 领先 0.15，但基准风险只有策略一半，且含 QQQ 赢家偏差。 |
| 15 | [1110](reviews/15_1110_stock_market_forecasting_using_dragan_an.md) R | 1.03 | 0.98 | 0.69 | 0.288 | 0.060 | 11.0 | 4 | 个股 | FAIL | 作废 | 领先 SPY 0.29 全来自 6 只赢家股；对同池等权落后 0.24，不如随机选股。 |
| 16 | [1024](reviews/16_1024_when_to_efficiently_rebalance_a_portfoli.md) | 1.03 | 0.91 | 0.92 | -0.011 | -0.007 | 17.0 | 7 | ETF | CONCERN | 作废（作为调仓规则研究可保留结论“无差别”） | 调仓规则对日历调仓无差别。 |
| 17 | [1003](reviews/17_1003_multivariate_range_value_at_risk_and_cov.md) | 1.02 | 0.79 | 0.74 | 0.051 | 0.269 | 10.0 | 5 | ETF | CONCERN | 作废 | 领先 <0.1，IS 落后。 |
| 18 | [1012](reviews/18_1012_robust_optimal_investment_and_consumptio.md) | 1.02 | 0.89 | 0.85 | 0.034 | 0.394 | 16.0 | 6 | ETF | CONCERN | 作废 | 领先 0.03，IS/OOS 方向相反。 |
| 19 | [978](reviews/19_978_convex_scalarizations_of_the_mean_varian.md) | 1.01 | 0.80 | 0.77 | 0.035 | -0.330 | 16.0 | 5 | ETF | CONCERN | 作废 | IS 大幅领先、OOS 大幅落后。 |
| 20 | [865](reviews/20_865_joint_return_and_risk_modeling_with_deep.md) | 1.00 | 0.95 | 1.18 | -0.230 | — | 8.1 | 4 | 个股 | FAIL | 作废 | 落后自带的同池等权 0.23；标题数字来自赢家股池。 |
| 21 | [994](reviews/21_994_dynamically_optimal_portfolios_for_monot.md) | 1.00 | 0.82 | 0.78 | 0.037 | -0.066 | 17.0 | 8 | ETF | CONCERN | 作废 | 领先 <0.1，OOS 落后。 |
| 22 | [872](reviews/22_872_simple_portfolios_that_deliver_consisten.md) | 0.99 | 0.71 | 0.56 | 0.151 | — | 20.0 | 6 | ETF | CONCERN | 复核（用波动匹配基准） | 领先 0.15，但风险只有基准一半，需要波动匹配后再比。 |
| 23 | [661](reviews/23_661_onflow_a_model_free_online_portfolio_all.md) | 0.99 | 0.88 | 0.88 | -0.001 | — | 16.0 | 5 | ETF | CONCERN | 作废 | 与每日等权完全一样。 |
| 24 | [867](reviews/24_867_multi_periods_mean_dcvar_optimization_a.md) | 0.98 | 0.88 | 0.77 | 0.104 | 0.069 | 16.0 | 4 | ETF | CONCERN | 复核 | 领先小但 IS/OOS 一致。 |
| 25 | [990](reviews/25_990_sizing_the_bets_in_a_focused_portfolio.md) | 0.97 | 0.90 | 0.82 | 0.078 | 0.123 | 14.0 | 5 | 个股 | CONCERN | 作废 | 8 只存续股对 SPY，没有同池基准。 |
| 26 | [790](reviews/26_790_goal_based_portfolio_selection_with_ment.md) | 0.97 | 0.85 | 0.83 | 0.017 | 0.089 | 16.0 | 5 | ETF | CONCERN | 作废 | 领先 0.02。 |
| 27 | [1010](reviews/27_1010_mean_variance_portfolio_selection_in_jum.md) | 0.97 | 0.81 | 0.79 | 0.017 | 0.410 | 17.8 | 7 | ETF | CONCERN | 作废 | 领先 0.02。 |
| 28 | [571](reviews/28_571_robust_and_sparse_portfolio_selection_qu.md) | 0.97 | 0.90 | 0.80 | 0.104 | 0.030 | 13.0 | 6 | 个股 | FAIL | 作废 | 自审 FAIL（成交日收盘定量）+ 50 只存续股。 |
| 29 | [1092](reviews/29_1092_hyper_adaptive_momentum_dynamics_for_nat.md) R | 0.97 | 0.84 | 0.65 | 0.187 | — | 16.0 | 5 | ETF | CONCERN | 继续（事前登记的前瞻检验） | 第二值得继续：明显优于随机选 4 只，但对 SPY 几乎无优势、成本敏感。 |
| 30 | [781](reviews/30_781_a_krasnoselskii_mann_proximity_algorithm.md) | 0.96 | 0.65 | 0.57 | 0.085 | — | 16.0 | 7 | ETF | CONCERN | 作废 | 低波动被现金抬高；OOS 衰减严重。 |

## 文件

| 文件 | 内容 |
|---|---|
| `README.md` | 本文件 |
| `table_30.md` | 30 个策略总表 |
| `table_5_repro.md` | 5 个复现对照：同池等权、逆波动率、SPY、自助法 CI、OOS、发表后、盈亏平衡成本、DSR、随机安慰剂 |
| `defects_ranking.md` | 共性缺陷排行（前 30 和全部 343 两个口径） |
| `reviews/NN_<目录名>.md` | 30 份单策略审阅，每份一页：声明数字、机械检查、8 项人工审阅、结论和建议（复现的 5 份附复现结果） |
| `repro/results_<id>.json` | 5 个复现的全部数字（成本分档、IS/OOS、CI、DSR、安慰剂、发表后） |
| `repro/headline_check.json` | 作者代码重跑与文件头的逐项比对 |
| `repro/repro5.py`、`postpub.py`、`run_hooked.py`、`compare_headline.py`、`fetch_data.py`、`qstats.py` | 复现脚本（`qstats.py` 沿用第二轮） |
| `repro/data/` | 本次抓取的 Yahoo 复权收盘/开盘快照和 Ken French 日度 RF |
| `repo_copy/<id>_cached`、`<id>_fresh` | 5 个策略的 strategy.py 和 config.yaml **逐字节副本**（已 cmp 验证），分别用作者缓存和新下载数据运行；`run_hooked.log` 是运行输出，`caps.pkl` 是截获的逐日收益 |
| `pending_parsed.json`、`pending_summary.json` | 343 个 pending 的解析结果 |
| `top30.json`、`metrics_top30.json`、`mech_top30.json` | 选样与机械检查结果 |
| `notes/` | 每个策略的摘要（briefs）、343 个的总体统计、页面顺序 |
| `scripts/` | 解析、排名、机械检查、页面生成脚本；`notes_manual.py` 是我的人工判断原文 |

复现命令（用 `python3`，只读用它，没有改动）：
`python repro/fetch_data.py` → `python repro/run_hooked.py <repo_copy 目录> <输出 pkl>` → `python repro/compare_headline.py` → `cd repro && python repro5.py 1077 1016 1110 1092 573 && python postpub.py` → `python scripts/gen_pages.py`。

## 方法与口径

- 机械检查（30 个）：日志 sha256 与 backtest_results 一致、RESULTS_JSON 与日志一致、仓库代码与运行目录副本逐字节相同（30 个全部通过）；grep 前视模式；读取参数组数、稳健性变体、成本、基准、样本。
- 人工审阅（30 个）：读每个 README 的数据与执行、稳健性、已知缺陷段，作者自审的主要问题段，以及 strategy.py 里信号窗口、成交时点、标签和指标函数的代码行。没有逐行读完每个文件的全部代码。
- 复现（5 个）：策略逐日收益来自作者代码的逐字节副本（`run_hooked.py` 只截获 `metrics()` 的输入，不改逻辑），**模型本身不是独立重写的**；无风险利率、基准、成本分档、自助法（21 日循环区块、4000 次）、DSR、随机安慰剂（200 次）是独立代码。基准引擎：月末信号、次月首日开盘按复权开盘价成交、单边成本按成交额收取。策略的成本分档按作者逐日换手做一阶调整：r_k = r + 换手 × (默认成本 − k)。

## 局限

1. 25 个没有复现的策略，数字取自文件头（已核对与日志、代码一致），基准对比用的是作者自带基准，其中 10 个的自带基准是 SPY 而不是同池。
2. 个股池数量（约 71）是启发式统计（config 里不是已知 ETF 的代码 ≥3 个），可能有少量误判。
3. 1110 和 1092 的随机安慰剂每月等权选 k 只，没有模拟作者的权重方式；573 没有做安慰剂。
4. 自助法和 DSR 都假设试验之间独立；pending 策略高度相关，有效独立试验数小于 3140，但即使 N=68，5 个复现策略对同池等权的差也都不显著。
5. Yahoo 复权序列会修订。今天新下载的数据与作者 11 月 27–29 日的缓存给出完全相同的结果，说明近期没有漂移。快照在 `repro/data/` 和 `repo_copy/*_cached/data_cache/`。
