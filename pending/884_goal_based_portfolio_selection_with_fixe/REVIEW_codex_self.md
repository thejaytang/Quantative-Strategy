# REVIEW（Codex 自审）— 884_goal_based_portfolio_selection_with_fixe

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 05:30:23 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器提供的官方复跑，本会话未重新运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/884_goal_based_portfolio_selection_with_fixe_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 05:17:02 CET（Europe/Oslo）开始，退出码 0，墙钟耗时 27 秒，脚本计时 25.88 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/884_goal_based_portfolio_selection_with_fixe_self/codex_rerun_logs/rerun_20261128_051813.log`，实算 SHA-256 为 `b1981e8dc390bf433b0455a2347860fe6ead24a2b1b8f4ba34411e3d1641acc0`。与 `backtest_results.md:6–10` 的运行记录、散列和全样本成交腿数一致。结果文件记载的命令和日志使用归档路径，审查副本中的 `logs/run_20261128_051702.log` 与所供日志逐字节一致。见 `backtest_results.md:5–8`、`codex_rerun_logs/rerun_20261128_051813.log:31`。

## 数字核对

`backtest_results.md` 的完整日志块与所供日志逐字节一致。IS、OOS、全样本及全样本基准的指标行也与 `RESULTS_JSON` 对应字段相同。IS 有 63 个成交腿，OOS 有 36 个，全样本合计 99 个。成交腿来自模拟持仓金额变动或期末清仓，涵盖周期内的调仓。见 `backtest_results.md:9,15–46`、`strategy.py:281–287,334–349,400–401,486–487`。

```text
IS: {"cagr": 0.04587847275400114, "ann_vol": 0.05692508816278146, "sharpe": 0.8165402948986822, "sharpe_excess": 0.7724441588757992, "max_drawdown": -0.08418017836786751, "total_return": 0.5649591820685076, "turnover": 2.005086381832017, "n_trades": 63}
BENCHMARK IS: {"cagr": 0.07594168264925605, "ann_vol": 0.09683430189344748, "sharpe": 0.8044357822599657, "sharpe_excess": 0.77823186545907, "max_drawdown": -0.17100750188878144, "total_return": 1.0767429447295895, "turnover": 1.3373809841754756, "n_trades": 250}
IS GOALS: {"completed_cycles": 5, "both_funded": 2, "mean_weighted_shortfall": 0.0011624474809074005}
BENCHMARK IS GOALS: {"completed_cycles": 5, "both_funded": 4, "mean_weighted_shortfall": 0.0009068017644876704}
OOS: {"cagr": 0.031905340961259965, "ann_vol": 0.07906752180406725, "sharpe": 0.4366555178987233, "sharpe_excess": 0.1490224284781585, "max_drawdown": -0.16430262157893338, "total_return": 0.20706569919695217, "turnover": 1.882602176728472, "n_trades": 36}
BENCHMARK OOS: {"cagr": 0.11098060692107037, "ann_vol": 0.1169632753443202, "sharpe": 0.9586024231284058, "sharpe_excess": 0.7642674068776066, "max_drawdown": -0.20306755422907075, "total_return": 0.8787808220955433, "turnover": 1.3802135658290593, "n_trades": 150}
OOS GOALS: {"completed_cycles": 3, "both_funded": 2, "mean_weighted_shortfall": 0.004018684780750403}
BENCHMARK OOS GOALS: {"completed_cycles": 3, "both_funded": 2, "mean_weighted_shortfall": 0.0006127591465635573}
FULL: {"cagr": 0.04061564248703475, "ann_vol": 0.06609626148043765, "sharpe": 0.635395261637049, "sharpe_excess": 0.48324515188754924, "max_drawdown": -0.1643026215789325, "total_return": 0.8890085493182132, "turnover": 1.959147199093231, "n_trades": 99}
BENCHMARK FULL: {"cagr": 0.08895203649005645, "ann_vol": 0.10482873316105006, "sharpe": 0.8655376539007084, "sharpe_excess": 0.7692174995431207, "max_drawdown": -0.2030675542290712, "total_return": 2.901744816980148, "turnover": 1.3534458620435608, "n_trades": 400}
FULL GOALS: {"completed_cycles": 8, "both_funded": 4, "mean_weighted_shortfall": 0.0022335364683485266}
BENCHMARK FULL GOALS: {"completed_cycles": 8, "both_funded": 6, "mean_weighted_shortfall": 0.000796535782766128}
```

## 主要问题

1. **中｜固定存续基金与回顾性切分。** 样本只覆盖事后指定的 SPY、SHY、BIL，配置没有当时的选基记录或退市替代规则。脚本把截至 2019-01-02 的数据用于 IS 压力测试，OOS 日收益从 2019-01-03 开始，默认配置直接进入全段运行。截断重放证明这份快照上追加 OOS 行未改变 IS 每日结果，无法追溯参数或标的最初选定的时间。OOS 仅有三个完整周期，策略的年化收益与超额 Sharpe 均低于同费率基准，平均加权缺口更大。见 `config.yaml:2–10`、`strategy.py:447–475`、`README.md:43,48–49`、`codex_rerun_logs/rerun_20261128_051813.log:21–24`。
2. **中｜执行和现金口径偏理想。** 每次成交事件扣 20 美元固定费，双边 ETF 名义成交额另扣 2 bps 成本和 3 bps 滑点。基准用相同方式收费。模型假设可用零碎份额，并按用于定量的同一开盘报价完成两腿交易。固定滑点覆盖不了价差、冲击和容量变化，税费和交收亦未计。除息日收盘提前将应收分配纳入可用现金，实际派息前的调仓或提款可能因此高估可用资金。见 `config.yaml:11–16`、`strategy.py:127–144,270–294,333–357`、`README.md:30–32,52–53`。
3. **中｜论文模型与实现有已披露的差异。** 原论文第 2、3、7 节建立单只风险资产与无风险账户的连续时间模型，第 8 节用有限差分和惩罚法计算假设市场。本实现保留期限、加权缺口和固定费机制，以 SPY、SHY 两只价格会波动的 ETF 做月度 Bellman 递推，并离散化权重及中期出资档位。递推比较等待时把闲置现金近似并入防守仓，模拟持有的现金实际不计息，可能改变调仓阈值。README 已披露这些近似。见 `strategy.py:158–182,205–237,253–266,329–357`、`README.md:7–15,50–52`。[论文正文](https://arxiv.org/html/2510.21650v1)
4. **低｜全额提款边界。** 当开盘提款恰好等于开盘组合价值时，日收益沿用初始化的零值，分母为零的情形缺少单独口径。未发现该分支影响默认结果的证据。见 `strategy.py:358–363`。
5. **低｜审查文件名。** 结果归档中的审查文件名仍写作 `REVIEW_codex_self.md`，本次交付文件为 `REVIEW_OUT.md`。见 `backtest_results.md:4`。

## 数据与滞后

正式配置只读取 Yahoo Finance 的免费公开日线与公司行动，经 `yfinance` 下载或从本地缓存读取。SPY、SHY 用于模拟持仓，BIL 用于滚动利率代理和超额 Sharpe。执行路径无 CRSP、WRDS、PERMNO、付费数据接口、加密货币抓取、券商接口或下单代码。使用拆股一致的开收盘价，单独计入股息和资本利得分配，不读取 `Adj Close`。见 `config.yaml:2–5`、`strategy.py:39–110,113–124,301–304,383–397,430–442`。[Yahoo Finance 公开行情](https://finance.yahoo.com/quote/SPY/history/)

首轮检查确认收盘信号以至少一个交易日的滞后排队。默认首笔为周期起始日收盘发信号、下一交易日开盘执行，其后在月初开盘执行此前的收盘信号，终期依日程在开盘变现。输入来自截至信号收盘的价格与公司行动，无宏观或财报发布序列。见 `config.yaml:12`、`strategy.py:113–124,295–297,319–325,333–371`。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独复读数据进场、信号和执行分支。日期须逐标的一致且有序，已有行情行中的空值或无效报价会报错，没有前填、后填或用日后行情补缺。月初按历史会话索引定位，程序未用独立交易所日历检查三只基金同时缺行。滚动估计用当日及前序行，递推的未来状态来自按信号日参数生成的情景，实际后续收益和目标达成结果未回流到信号。开盘成交完成后才记当日分配、读当日收盘并形成下一信号。无同日收盘信号在同一收盘成交。见 `strategy.py:86–124,205–248,305–325,329–380`。
- **发布与到账。** Yahoo 缓存保留下载时间，对分配额的原始公告时间和事后更正没有逐日快照。程序假定除息日收盘已知分配额，并同时把应收当现金，无法凭日志确认逐日发布时间或实际到账。当天开盘定量发生在该入账之前。见 `strategy.py:54–60,71–80,98–105,344–370`、`README.md:41,53`。
- **幸存者偏差。** 发行人资料显示三只基金在 2007-06-01 预热前均已成立。副本三份报价覆盖同一组交易日，无上市前报价回填。代码直接交易 ETF，不读 S&P 500 成分，也未按期末指数成分回选证券。事先固定这三只已上市基金在当时即可执行，但当前配置无基于当时信息选出这三只基金的记录，也没有退市、停牌后的替代或估值规则，故保留固定存续基金的选择偏差。见 `config.yaml:2–10`、`strategy.py:86–110,301–307,434–442`、`README.md:48`。[SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [SHY 发行人资料](https://www.ishares.com/us/literature/fact-sheet/shy-ishares-1-3-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 前次收盘存入成交日、周期月份、目标权重和拟提款额。成交日先用开盘价乘旧份额得到两腿市值，再用已入账现金和开盘可变现额约束提款。`post_trade_value` 用这些开盘市值和费用求出自融资的目标剩余金额，用目标权重分配两腿。成交名义额由新旧市值之差计算，新份额等于目标名义金额除以同一开盘价。终期开盘净变现额为正时，清仓数量等于此前持有的份额。收盘价及当日分配均在成交后进入估值或下一次信号，未用于本次份额、名义额或目标剩余金额。见 `strategy.py:127–144,270–287,333–357,364–371`。

## 参数敏感性

- 执行参数包括初始本金、费用和信号滞后。两个目标金额分别为本金的 36% 和 72%，期限为第 12 和 24 月，重要性权重为 1.0 和 0.2。市场估计采用 252 日协方差窗口、63 日 BIL 窗口和 5% 年化股票溢价。数值求解还依赖财富和权重网格、10 个百分点的目标权重步长、中期出资档位与求积节点。见 `config.yaml:11–37`、`strategy.py:113–124,158–182,205–237`。
- 官方日志共六组，全部在截断的 IS 数据上运行。目标金额同步下调或上调 2% 时，IS 年化收益从约 4.59% 变为约 3.37% 或 5.73%，成交腿从 63 变为 40 或 66。小幅目标改动已显著改变收益和交易路径，两项目标均达成的周期数维持在五个中的两个。见 `strategy.py:413–427,447–459`、`codex_rerun_logs/rerun_20261128_051813.log:4–10,30`。
- 固定费改成 15 或 25 美元时，分别出现 71 或 58 个成交腿，两项目标均达成的周期数分别为一个或两个。费用和滑点均翻倍时有 53 个成交腿，平均加权缺口由默认的 0.0011624474809074005 升至 0.0014713027744603657。这些结果表明费用会改变策略的调仓决策和目标结果。默认财富格距远大于折算至本金的固定费，较窄的等待区可能受插值影响。官方日志未覆盖滚动窗口、股票溢价、期限、权重步长、财富网格或求积精度的变动，无法据此判断这些参数的稳定性。仅沿用官方 IS 结果，本会话没有增加试跑或按 OOS 选择参数。见 `config.yaml:15–32`、`strategy.py:147–155,163–175,217–237`、`codex_rerun_logs/rerun_20261128_051813.log:5–6,11–16`。

## 建议

- 在后续研究中事前冻结标的选择、生效和退市处理规则，保存当时可见的行情及公司行动记录。把应收分配和可支用现金分开，按实际派息日释放余额。
- 保留当前默认配置及官方结果。在 IS 中分别检验财富网格、目标权重步长、滚动窗口和股票溢价，并对照现有基准和目标缺口。把实际采用的审查文件名同步到归档索引。
