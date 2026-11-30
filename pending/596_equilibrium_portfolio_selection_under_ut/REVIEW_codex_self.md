# REVIEW（Codex 自审）— 596_equilibrium_portfolio_selection_under_ut

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，本会话未编写此策略副本。
- 审查时间：2026-11-27 18:38:59 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器已回测的官方日志。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/596_equilibrium_portfolio_selection_under_ut_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 18:29:35 CET（Europe/Oslo），耗时 30 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/596_equilibrium_portfolio_selection_under_ut_self/codex_rerun_logs/rerun_20261127_183007.log`，实算 SHA-256 为 `4eb5696a5b7f620911d35252db8c57cc58cc891147317994e1f7f4293f8d9aa1`。`backtest_results.md:5–8` 的所记目录和日志路径与编排器提供的路径不同，两个本地副本 `logs/run_20261127_182935.log`、`logs/official_run.log` 具有同一摘要。`backtest_results.md:15–35` 的整段日志逐字节相符，报告的开始时间、耗时、退出码、摘要及结果数字均一致。本会话未再运行策略。

## 数字核对

`backtest_results.md:9` 的全样本 `n_trades=530` 与日志一致，其中 IS 242 笔、OOS 288 笔。代码按超过阈值的单标的名义额变动计数，154 是计划调仓日数。`RESULTS_JSON` 与分行输出的 IS、OOS、全样本及全样本 SPY 指标也逐字段相符。见 `strategy.py:249–256, 281–283, 334–358` 和本节日志原文。

```
EXECUTION_AUDIT: lag=1 sessions, first_fill=2014-01-03, scheduled_fills=154, min_cash=3.22550146314e-18
LOOKAHEAD_CHECK: lagged open fills, completed scenario intervals, close-observed ETF states, adjusted price ratios, identical IS targets with OOS rows removed
IS: {"cagr": 0.08900942751204255, "ann_vol": 0.11110663247447894, "sharpe": 0.8232184908638394, "sharpe_excess": 0.7577175272142587, "max_drawdown": -0.15266156537699982, "total_return": 0.6668477561618276, "turnover": 2.7789401270898617, "n_trades": 242}
OOS: {"cagr": 0.10866883578056807, "ann_vol": 0.16633472014952727, "sharpe": 0.7042413887907264, "sharpe_excess": 0.5397994718333486, "max_drawdown": -0.34495326449322095, "total_return": 1.0195610230136154, "turnover": 3.0137004551635256, "n_trades": 288}
FULL: {"cagr": 0.09942587613528309, "ann_vol": 0.143150292150608, "sharpe": 0.7343742211639024, "sharpe_excess": 0.6089639238827314, "max_drawdown": -0.3449532644932205, "total_return": 2.3663007596421455, "turnover": 2.9038497903382297, "n_trades": 530}
BENCHMARK: SPY buy and hold from first strategy fill
BENCHMARK_IS: {"cagr": 0.12030955926366516, "ann_vol": 0.1307470406987524, "sharpe": 0.9345684395494369, "sharpe_excess": 0.878986607298227, "max_drawdown": -0.193488962502936, "total_return": 0.975316440601949, "turnover": 0.16680401521093757, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.1493942284337182, "ann_vol": 0.19958295796266257, "sharpe": 0.7978372089755579, "sharpe_excess": 0.6606635503495971, "max_drawdown": -0.3371725882604557, "total_return": 1.5822907145832703, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.1356919095272182, "ann_vol": 0.17083948264846197, "sharpe": 0.8306127815646838, "sharpe_excess": 0.725452307656317, "max_drawdown": -0.3371725882604557, "total_return": 4.100841302930063, "turnover": 0.07805208025054718, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RUN_STATUS: 已回测
RESULTS_JSON: {"strategy": "596_equilibrium_portfolio_selection_under_ut", "data_range": {"start": "2014-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.08900942751204255, "ann_vol": 0.11110663247447894, "sharpe": 0.8232184908638394, "sharpe_excess": 0.7577175272142587, "max_drawdown": -0.15266156537699982, "total_return": 0.6668477561618276, "turnover": 2.7789401270898617, "n_trades": 242}, "oos": {"cagr": 0.10866883578056807, "ann_vol": 0.16633472014952727, "sharpe": 0.7042413887907264, "sharpe_excess": 0.5397994718333486, "max_drawdown": -0.34495326449322095, "total_return": 1.0195610230136154, "turnover": 3.0137004551635256, "n_trades": 288}, "full": {"cagr": 0.09942587613528309, "ann_vol": 0.143150292150608, "sharpe": 0.7343742211639024, "sharpe_excess": 0.6089639238827314, "max_drawdown": -0.3449532644932205, "total_return": 2.3663007596421455, "turnover": 2.9038497903382297, "n_trades": 530}, "benchmark": {"ticker": "SPY", "cagr": 0.1356919095272182, "ann_vol": 0.17083948264846197, "sharpe": 0.8306127815646838, "sharpe_excess": 0.725452307656317, "max_drawdown": -0.3371725882604557, "total_return": 4.100841302930063, "turnover": 0.07805208025054718, "n_trades": 1}}
```

OOS 策略年化复合收益约 10.87%，同期 SPY 约 14.94%。策略年化波动较低（16.63% 对 19.96%），但以 BIL 为基准的超额夏普较低（0.540 对 0.661），最大回撤也较深（−34.50% 对 −33.72%）。

## 主要问题

1. **中｜ETF 池含幸存者及事后纳入偏差。** 回测对六只全区间有行情、现仍存续的产品给出条件性结果。README 已披露选样方式。代码没有当时可执行的跨产品筛选规则，也没有终止上市或清盘后的处理路径。偏差大小无法从现有日志估计。`config.yaml:2–5`，`strategy.py:97–118, 188–202, 301–310`，`README.md:37`。
2. **中｜开盘成交和成本口径简化。** 按各标的已实现的开盘价定量，并假设能以这些价格完成整组交易。固定 3 bps 费用和 2 bps 滑点分别按每笔买卖的名义额扣除，预算同时覆盖交易与扣费。模型没有开盘竞价排队、部分成交或随规模变化的冲击，使用复权分数单位。费用与滑点已披露，求解目标使用费前情景。`config.yaml:20–21`，`strategy.py:63–65, 139–151, 222–259`，`README.md:14, 28–30, 37`。
3. **中｜样本外切分可核对，规格事前锁定缺少留痕。** `README.md:31` 声称参数在查看 OOS 前固定。现有材料能确认程序只在 IS 执行预设变体，默认权重通过 IS 截断对照，且 OOS 接续 IS 持仓。文件中没有足以确认人工选定参数和 ETF 池先后顺序的带时间戳记录。论文于 2025 年首次公开，较早历史区段的结果属于回溯。`config.yaml:7–10, 11–28`，`strategy.py:286–291, 314–336`。[arXiv 提交记录](https://arxiv.org/abs/2511.05861)
4. **低｜共同缺失的交易日可能通过校验。** 下载分支比较各品种与 SPY 返回的日期，读取缓存时检查首尾、排序、重复和价格有效性。缺少独立交易所日历核对，所有品种共同漏掉一日时仍可能通过，影响月初信号和顺延交易日。现有缓存的日期顺序与价格字段检查通过。`strategy.py:85–118, 191–200`。

论文与 README 对照后，代码复用了论文式（2.1）的指数效用和终点累计对数收益方差，并沿用第 6 节基准 `ζ` 和 `γ`。代码采用三状态经验分布、两期向后求解和逐月滚动，README 将该实现界定为离散近似，并明确说明论文的连续时间 BSDE、两年期限和均衡保证未移植。约束是每只风险 ETF 各自的调仓目标权重上限，持有期间可随价格漂移。`strategy.py:139–185, 201–202, 249–259`，`README.md:10–14`。[论文全文第 2 节](https://arxiv.org/html/2511.05861v2#S2) · [第 6 节](https://arxiv.org/html/2511.05861v2#S6)

## 数据与滞后

- 唯一外部行情入口是通过 `yfinance` 读取 Yahoo Finance 免费公开的 SPY、VEA、IEF、GLD、VNQ、BIL 日线开盘价与收盘价，或读入该来源的本地缓存。未见 CRSP、WRDS、PERMNO、付费接口、加密货币取数、券商或下单代码。缓存记录的采集时间与日志第 1 行相同，字段与配置一致。`config.yaml:2–5`，`strategy.py:68–118, 301–312, 334–341`。[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- 每月首个交易日收盘，以 SPY 和 IEF 相对 BIL 的过去 63 个交易日回报构造状态。默认下一个交易日开盘成交。历史收益区间只纳入截至信号收盘已经结束的部分。信号不依赖宏观、财报或指数成分发布日期。BIL 单日收益率在指标层用于计算超额夏普。`config.yaml:15–19`，`strategy.py:132–136, 193–215, 266–278, 334–336`。
- IS 截至 2019-12-31，OOS 按交易日切在其后。程序用默认规格生成全程持仓，再按日期汇总，并核对截断 IS 与全区间算出的 IS 调仓日及目标权重。该断言使用同一批复权数据，无法检验供应商历史修订。`config.yaml:7–10`，`strategy.py:286–291, 314–336`。

## 第二遍：滞后与幸存者偏差

- **执行和标签。** 独立沿缓存日期及 `regime_series` → `rebalance_targets` → `simulate` 重读。每个成交日都晚于对应信号日，历史窗口中每段收益的末端开盘不晚于该信号日，配对的后续状态在该历史末端开盘前一交易日收盘已知。组装整列数组后，优化器只收到上述切片和当期信号状态。回测行情路径没有前填、后填或以收盘补开盘，缓存报价均为有效正数。未发现同收盘成交、未来标签泄漏或遗漏所用输入的发布滞后。`strategy.py:85–118, 132–136, 166–185, 193–216, 239–261`。
- **ETF 上市、退出与指数。** 六个品种均在 2007-08-01 预热开始前已推出，最晚的 VEA 于 2007-07-20 成立。缓存从预热日起就有全部品种的报价，未见将 ETF 收益回填到成立前。读取的是基金自身历史行情，未读取当前指数成分回填历史。若某只 ETF 中途退市或单独漏掉某个交易日，完整数据要求可能使下载直接中止，代码没有当时选入、剔除或清盘赎回规则。名单本身可以在 2014 年买入，但事后以持续存续和全区间历史为条件无法在 2014 年执行。`config.yaml:2–8`，`strategy.py:85–118, 188–202, 301–310`，`README.md:37`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [VEA](https://investor.vanguard.com/tools-calculators/etf-fund-comparison-tool?Ticker=vea%2Cvgk) · [IEF](https://www.ishares.com/us/products/239456/ishares-710-year-treasury-bond-etf?ihpq=true&qt=IEF) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [VNQ](https://investor.vanguard.com/investment-products/list/etfs?assetclass=sector_specialty&managementstyle=index) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 成交日先用 `units * opens` 计量已有头寸，与现金合计为开盘预算。`allocate_at_open` 仅用该预算、旧头寸、此前信号生成的权重和费率求出扣费后目标名义金额及剩余现金，再用 `new_positions / opens` 换算目标单位。净成交数量是新旧单位之差，成交名义额是新旧开盘头寸金额之差的绝对值。成交日收盘只在上述步骤之后用于净值与收益记录。`strategy.py:193–216, 222–236, 239–261`。

开盘输入为复权报价。`yfinance` 用复权收盘与原收盘之比取得调整因子，再乘原开盘。按 Yahoo 的乘性规则，成交日之后的拆分或分红给同一品种截至该开盘的历史价格乘上共同因子，旧持有单位以反向比例换算，因此开盘头寸金额、成本预算和成交金额不变。这里的单位是复权分数单位。单次历史快照无法检验供应商后续修订，开盘定量并按同一开盘价成交也是模拟假设。`strategy.py:68–74, 222–259`，`README.md:28–30`。[yfinance 复权源码](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · [Yahoo 复权规则](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

- 默认规格为 `ζ=1.0`、`γ=0.1`、两期滚动、72 个已完成月度区间、63 个交易日状态窗口、24 个等效合并观测、每只风险 ETF 上限 45%、一日信号滞后、每笔买卖 3 bps 费用加 2 bps 滑点。资产池和月频也是重要规格选择。`config.yaml:2–5, 11–28`，`strategy.py:132–151, 166–215`。
- 官方日志共列 7 种规格（默认加 6 个 IS 变体）。单独改变 `ζ` 至 0.75 或 1.25、改变 `γ` 至 0.05 或 0.15，IS 年化复合收益在 8.83%–8.96% 之间，默认约 8.90%。一期模型 IS 年化复合收益约 8.89%，与两期的差距小于 0.01 个百分点，现有对照未显示两期结构有明显增益。费用和滑点各升到 10 bps 后，IS 年化复合收益降至约 8.45%，超额夏普由 0.758 降至 0.720。见复用日志第 4–9、12、19 行。`strategy.py:314–325`。
- 上述数字只支持已测试范围内的局部判断。状态稀疏时，由 `n/(n+24)` 决定该状态样本相对合并分布的权重，其中 `n` 为该状态在窗口中的观测数。改变状态窗口、场景窗口或收缩强度都可能改变估计和所触及的权重边界。日志没有覆盖这些参数、换池、调仓日或开盘成交条件的扰动。本会话的敏感性判断仅依据官方日志和代码，未另做探针或按 OOS 表现选参。`strategy.py:154–159, 166–185, 193–215`。

## 建议

1. 在后续研究中预先登记 ETF 候选池、上线与退出规则及规格冻结时间，保留逐期可得的产品资料，并在相同样本、资产池和成本口径下比较一期与两期模型。
2. 用独立交易所日历补齐共同缺日检查，保存原始开盘行情和公司行动记录，进一步检验较晚开盘后成交及规模相关成本的影响。
3. 统一报告的运行目录与日志存档路径说明，并明确 45% 是单只风险 ETF 的调仓目标上限。保留样本外结果及已披露的选样局限。
