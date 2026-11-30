# REVIEW（Codex 自审）— 750_single_period_portfolio_selection_via_in

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，未参与编写此副本。
- 审查时间：2026-11-27 19:42:37 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑，本会话未再次运行。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/750_single_period_portfolio_selection_via_in_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:39:02 CET（Europe/Oslo）开始，耗时 1 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/750_single_period_portfolio_selection_via_in_self/codex_rerun_logs/rerun_20261127_193920.log`，实算 SHA-256 为 `df82f1b747d74d66c8229f390f7a4a331f298a8f1c125afac7ae56efd37c5a32`。哈希与 `backtest_results.md:8` 一致，结果与 `backtest_results.md:9`、`backtest_results.md:15-30` 一致。

## 数字核对

报告内嵌的完整日志与官方日志逐字节一致。样本内、样本外、全样本的策略及基准指标均与末行 `RESULTS_JSON` 对应字段一致。策略记录 65、59、124 次标的级模拟成交，两个分段之和等于全样本成交数。计数来自开盘调仓时超出容差的成交金额，并由日结果汇总（`strategy.py:173-207`、`strategy.py:226-227`、`strategy.py:300-301`）。

```text
ROBUSTNESS (IS only, default settings fixed before the run)
IS rho=0.25: {"cagr": 0.018236283788488405, "ann_vol": 0.1463805815053684, "sharpe": 0.19688206146824466, "sharpe_excess": 0.1806988684274238, "max_drawdown": -0.26391055557385645, "total_return": 0.17628494066388956, "turnover": 6.071652264271634, "n_trades": 57}
IS rho=0.75: {"cagr": 0.02163199896989365, "ann_vol": 0.14348478286696112, "sharpe": 0.2211340778502974, "sharpe_excess": 0.2046160029307482, "max_drawdown": -0.2545606539058848, "total_return": 0.2120006511909709, "turnover": 5.874765709637489, "n_trades": 70}
IS cost and slippage x2: {"cagr": 0.017549601350632438, "ann_vol": 0.14466615100701816, "sharpe": 0.19282822605219385, "sharpe_excess": 0.17646023153347065, "max_drawdown": -0.26062651823458516, "total_return": 0.16917727727929255, "turnover": 5.918847726542349, "n_trades": 65}
LOOK_AHEAD_CHECK: Close-only trailing inputs, fill at +1 session open. ETF prices and ex-date distributions only. Split-normalized quotes and forward links. Robustness ends in IS, and OOS uses unchanged default parameters.
DEFAULT IS: {"cagr": 0.020568160513277922, "ann_vol": 0.14467891688159398, "sharpe": 0.21329785619528435, "sharpe_excess": 0.19691694348966707, "max_drawdown": -0.25486969009164506, "total_return": 0.2007090585503859, "turnover": 5.921569327846191, "n_trades": 65}
BENCHMARK IS: {"cagr": 0.05544181445044205, "ann_vol": 0.08705304449450396, "sharpe": 0.6634474307877505, "sharpe_excess": 0.6354187574036765, "max_drawdown": -0.10677600808767318, "total_return": 0.6238155329805346, "turnover": 0.3861333465078595, "n_trades": 432}
DEFAULT OOS: {"cagr": 0.13152605465804612, "ann_vol": 0.15812834291358735, "sharpe": 0.8608545041366941, "sharpe_excess": 0.7015016782214228, "max_drawdown": -0.2947913001812056, "total_return": 1.3702823973092189, "turnover": 6.038690006933289, "n_trades": 59}
BENCHMARK OOS: {"cagr": 0.12225900322562988, "ann_vol": 0.10707360179733255, "sharpe": 1.1310615078782646, "sharpe_excess": 0.8950593790786907, "max_drawdown": -0.19769345145653028, "total_return": 1.2379818428651208, "turnover": 0.2786878961755446, "n_trades": 336}
DEFAULT FULL: {"cagr": 0.06769278629285536, "ann_vol": 0.15072587346302418, "sharpe": 0.510200444799511, "sharpe_excess": 0.42810345839497704, "max_drawdown": -0.29479130018120625, "total_return": 1.8460195457716981, "turnover": 5.97279507217852, "n_trades": 124}
BENCHMARK FULL: {"cagr": 0.08416207079835236, "ann_vol": 0.096330662664286, "sharpe": 0.887190205962387, "sharpe_excess": 0.7582564054369344, "max_drawdown": -0.19769345145653183, "total_return": 2.634069678972776, "turnover": 0.33913931256529634, "n_trades": 768}
PARAM_COMBOS_TRIED: 4
BACKTEST_STATUS: 已回测
```

## 主要问题

1. **严重度 中｜事后固定 ETF 池。** 调仓标的为四只事后选定、覆盖全样本的存续品种。代码没有当时可用的选池规则，也没有处理摘牌、清盘或替换。回测结论只适用于这组预选标的。等权基准采用同一资产池，因此同样受选池偏差影响（`config.yaml:2-3`、`strategy.py:234-235`、`strategy.py:295-296`、`README.md:37`）。
2. **严重度 中｜开盘成交及资金可用性采用简化模型。** 模拟按各标的当日开盘价同时定量和成交，允许小数份额，以固定比例扣费，未模拟各标的开盘时间差、买卖价差随时点变化或市场冲击。持仓分配在除息日按开盘价等价再投资，先于实际派付到账时即计入可用于调仓的组合价值（`strategy.py:110-115`、`strategy.py:173-204`、`README.md:23-24`、`README.md:37`）。[交易所开盘撮合规则](https://www.nyse.com/trade/auctions) · [iShares 分配日程及派付定义](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
3. **严重度 低｜对日期完整性的检查有限。** 程序拒绝单只 ETF 的缺失报价并检查首尾覆盖。若数据源对所有标的漏掉同一个交易日，仍可能按相邻记录计算收益和成交滞后，月末或月初漏日也可能改变调仓日。未发现该情形已影响官方结果（`strategy.py:70-84`、`strategy.py:271-278`）。
4. **严重度 低｜运行路径的记录不同。** `backtest_results.md:5-7` 记的是原目录命令和日志路径，本次引用编排器提供的副本路径。副本内两份日志、报告内嵌内容及报告记录的哈希均一致。

论文定理 2 的有限状态 CRRA 目标，以及第 IV 节式 (26) 和 (27) 的两步更新，与代码的目标相符。实现用 SLSQP 求带约束的权重子问题，并用原目标的单纯形一阶差距检查收敛。论文用指数梯度和 Armijo 回溯。README 已说明这一实现差异，以及滚动日收益估计和月度调仓是本研究的扩展（`strategy.py:120-167`、`README.md:7-11`）。[原论文第 III–V 节和附录 B](https://arxiv.org/html/2605.03184v2)

## 数据与滞后

唯一行情来源为 yfinance 读取的 Yahoo Finance 免费公开 ETF 日线和公司行动。正式输入包括开盘、收盘、现金分红、拆股及可选的资本利得分配。缓存获取时间 `2026-11-27T18:36:16+00:00` 与日志首行一致。BIL 的收益只进入超额 Sharpe 计算。代码未接入 CRSP、WRDS、PERMNO、加密资产数据、付费行情、券商接口或真实下单（`strategy.py:26-36`、`strategy.py:43-95`、`strategy.py:211-227`、`strategy.py:234-235`、`strategy.py:258-264`、`config.yaml:2-3`）。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [Yahoo Finance 公开历史行情示例](https://finance.yahoo.com/quote/IEF/history/)

单边费用 2 bp 加滑点 3 bp，与披露一致。代码按买卖成交额绝对值之和计提两项成本，求解留足成本后的目标持仓，月度等权基准使用相同费率和开盘时点（`config.yaml:11-12`、`strategy.py:173-191`、`strategy.py:246-247`、`strategy.py:293-299`、`README.md:21-25`）。

首个样本外目标使用截至 2018-12-31 收盘的窗口，于 2019-01-02 开盘执行。持仓与净值跨样本分界连续。稳健性试验止于样本内，正式样本外目标直接用配置中的默认参数，执行代码没有按样本外成绩选参。该时间切分的历史模拟早于论文公开（`config.yaml:4-10`、`strategy.py:265-298`、`README.md:22`、`backtest_results.md:30`）。[arXiv 版本记录](https://arxiv.org/abs/2605.03184)

## 第二遍：滞后与幸存者偏差

- **信号与报价。** 按月界建立 `fill = signal + lag`，默认月末收盘后的下一交易日开盘成交。相邻日期用于识别月界，在成交时已知。收益窗口止于信号日，求解器仅接收历史场景，没有成交日收益或前瞻标签。执行路径对开收盘缺失值报错，无报价前填或后填。收益指数向前累乘，收盘值在成交后进入当日估值（`strategy.py:69-84`、`strategy.py:110-117`、`strategy.py:159-167`、`strategy.py:198-206`、`strategy.py:248-252`、`strategy.py:271-278`、`config.yaml:10`）。
- **发布时间。** 执行路径没有宏观、财报或成分变动字段。分配额按除息日生效，代码和快照没有逐笔公告时间或修订历史。iShares 公布的日程以除息前一营业日盘后为公告时点，支持开盘已知的建模假设，历史逐笔可得性仍缺乏证据。除息日确认权益与到账之间的资金使用属于成交模型假设（`strategy.py:51-64`、`strategy.py:98-115`、`README.md:24`、`README.md:30-32`）。[iShares 公告与分配日程](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- **资产池。** 四只调仓 ETF 和 BIL 均在预热起点前成立。缓存从 2007-07-02 至 2025-12-31 的各已记录日期均有五只 ETF 的正值开收盘价。代码无需重建历史指数成分，也没有按今天的指数成分回填历史。标的代码在当时已存在，事后只选全期存续品种仍属于筛选偏差。缺行情会终止，代码没有清盘、摘牌或历史成分进出的处理规则（`config.yaml:2-7`、`strategy.py:66-84`、`strategy.py:234-235`、`strategy.py:262-264`、`README.md:37`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf) · [IEF](https://www.ishares.com/us/products/239456/ishares-7-10-year-treasury-bond-etf-ief) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日 `f` 传给定量函数的是 `open_index[f]`，其值为前一交易日收盘指数乘以 `(当日开盘价 + 当日除息额) / 前一交易日收盘价`。已有头寸和现金按这个开盘标记计算资金，扣足成本后求目标名义金额，再除以同一开盘标记得到合成份额。改变成交日收盘价、保持开盘和此前数据及分配额不变，目标份额、买卖金额和剩余现金均不变。成交日收盘价在成交后才用于估值（`strategy.py:110-115`、`strategy.py:173-191`、`strategy.py:198-206`）。

## 参数敏感性

- 默认参数为 252 个交易日窗口、CRRA 风险厌恶系数 0.50、月度调仓、滞后 1 个交易日及单边 2 bp 费用加 3 bp 滑点。固定 ETF 池、纯多头满配和无分散约束也直接影响结果（`config.yaml:2-15`、`strategy.py:139-155`、`strategy.py:271-275`）。
- 官方仅记录默认组合和三个样本内变体。默认年化收益约 2.06%，风险厌恶系数调为 0.25 或 0.75 后分别约 1.82% 和 2.16%，成交数分别为 57 和 70，默认是 65。费率和滑点同时翻倍时，年化收益降至约 1.75%，成交数仍为 65。三个变体的样本内年化收益和 Sharpe 均低于同口径等权基准（官方日志第 3–9、14 行）。
- 样本外默认组合的年化收益高于等权基准，Sharpe 较低且最大回撤更深。全样本默认组合的年化收益和 Sharpe 均低于基准，年化双边换手约为组合价值的 5.97 倍（官方日志第 10–13 行）。日收益样本均值的误差可能推动低风险厌恶、无权重分散约束的解集中于少数标的。窗口、调仓频率、滞后、资产池与参数间交互均无官方扰动结果，现有证据不足以判断这些维度的稳健性（`strategy.py:120-167`、`strategy.py:280-299`、`README.md:37`）。本次沿用官方样本内试验，未新增探针或调参。

## 建议

- 将本次结果按固定四只 ETF 的历史模拟入库，保留等权基准、时间切分及成交假设。若研究要推及更广的资产池，使用当时可获取的 ETF 名录和事先规定的入池、摘牌和清盘处理规则。
- 如需提高成交模型的精度，分别记账除息应收与派付现金，留存分配公告时点，并检查开盘后成交与按交易日历校验缺失报价的影响。
- 后续如测试窗口和调仓频率，事先限定少量样本内取值，冻结设定后再评价样本外表现。
