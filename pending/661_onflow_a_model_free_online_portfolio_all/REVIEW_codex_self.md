# REVIEW（Codex 自审）— 661_onflow_a_model_free_online_portfolio_all

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话没有编写策略副本。
- 审查时间：2026-11-27 19:05:22 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器已回测的日志，本会话未另跑回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/661_onflow_a_model_free_online_portfolio_all_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:01:29 CET（Europe/Oslo），退出码 0，耗时 5 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/661_onflow_a_model_free_online_portfolio_all_self/codex_rerun_logs/rerun_20261127_190147.log`，实测 SHA-256 为 `96e4240bae857996aadcd98c2bcd049b86f1419b2be869120393235cc3702b27`。摘要和内嵌输出均与 `backtest_results.md:8–9,15–27` 一致。`backtest_results.md:5–7` 记录原目录及原日志路径，复跑路径以编排器记录为准。

## 数字核对

`backtest_results.md:15–27` 与复跑日志逐字节一致，四行分段指标各自与 `RESULTS_JSON` 中的对应对象相等。样本内 12,580 笔、样本外 7,540 笔，合计 20,120 笔，与结果摘要一致。计数来自开盘再平衡中名义变动超过组合开盘价值 `1e-10` 的标的，含初始建仓。两段均有模拟买卖。`strategy.py:153–161,225–229,276–277`。

```text
DATA_FETCHED_AT: 2026-11-27T17:59:09+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distribution reinvestment at open
ROBUSTNESS: in-sample observations only
  tau=0.025, cost_bps=5, slippage_bps=2 {"cagr": 0.11211231859146653, "ann_vol": 0.09549807844414117, "sharpe": 1.1606968427842639, "sharpe_excess": 1.116089245776928, "max_drawdown": -0.13035326727096552, "total_return": 1.8890429291453121, "turnover": 1.5174730656900741, "n_trades": 12580}
  tau=0.075, cost_bps=5, slippage_bps=2 {"cagr": 0.11215848364292258, "ann_vol": 0.09557721636209691, "sharpe": 1.1602496692653665, "sharpe_excess": 1.1156798046883611, "max_drawdown": -0.13092739617676474, "total_return": 1.8902405235227953, "turnover": 1.5075614806145472, "n_trades": 12580}
  tau=0.1, cost_bps=5, slippage_bps=2 {"cagr": 0.11218137825846775, "ann_vol": 0.09561687830818874, "sharpe": 1.1600235756140829, "sharpe_excess": 1.1154726078585488, "max_drawdown": -0.1312125768749326, "total_return": 1.8908346117121893, "turnover": 1.5026299061232582, "n_trades": 12580}
  tau=0.05, cost_bps=15, slippage_bps=6 {"cagr": 0.10983300616832081, "ann_vol": 0.09558342628673289, "sharpe": 1.1382733329913624, "sharpe_excess": 1.0937420169660876, "max_drawdown": -0.13146821801372155, "total_return": 1.8304663077632637, "turnover": 1.5100946670380138, "n_trades": 12580}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.11213540914687936, "ann_vol": 0.09553755350266015, "sharpe": 1.1604742795034293, "sharpe_excess": 1.1158855091282796, "max_drawdown": -0.13064081476183065, "total_return": 1.889641878808869, "turnover": 1.512508258158633, "n_trades": 12580}
OOS: {"cagr": 0.12358567911525675, "ann_vol": 0.14924060979115936, "sharpe": 0.8556613210660267, "sharpe_excess": 0.680311154077222, "max_drawdown": -0.256778705414627, "total_return": 1.0083245544804549, "turnover": 1.684268654584182, "n_trades": 7540}
FULL: {"cagr": 0.11641267994286753, "ann_vol": 0.11853104999957201, "sharpe": 0.9885691971662887, "sharpe_excess": 0.8835687886234003, "max_drawdown": -0.256778705414627, "total_return": 4.803338738866898, "turnover": 1.576875722823078, "n_trades": 20120}
BENCHMARK (equal-weight daily, full): {"cagr": 0.1163068966015457, "ann_vol": 0.11831122490120126, "sharpe": 0.9893842117710088, "sharpe_excess": 0.8841881004711811, "max_drawdown": -0.2563668742116797, "total_return": 4.794564288486968, "turnover": 1.5882362643343013, "n_trades": 20120}
RESULTS_JSON: {"strategy": "661_onflow_a_model_free_online_portfolio_all", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.11213540914687936, "ann_vol": 0.09553755350266015, "sharpe": 1.1604742795034293, "sharpe_excess": 1.1158855091282796, "max_drawdown": -0.13064081476183065, "total_return": 1.889641878808869, "turnover": 1.512508258158633, "n_trades": 12580}, "oos": {"cagr": 0.12358567911525675, "ann_vol": 0.14924060979115936, "sharpe": 0.8556613210660267, "sharpe_excess": 0.680311154077222, "max_drawdown": -0.256778705414627, "total_return": 1.0083245544804549, "turnover": 1.684268654584182, "n_trades": 7540}, "full": {"cagr": 0.11641267994286753, "ann_vol": 0.11853104999957201, "sharpe": 0.9885691971662887, "sharpe_excess": 0.8835687886234003, "max_drawdown": -0.256778705414627, "total_return": 4.803338738866898, "turnover": 1.576875722823078, "n_trades": 20120}, "benchmark": {"cagr": 0.1163068966015457, "ann_vol": 0.11831122490120126, "sharpe": 0.9893842117710088, "sharpe_excess": 0.8841881004711811, "max_drawdown": -0.2563668742116797, "total_return": 4.794564288486968, "turnover": 1.5882362643343013, "n_trades": 20120}}
```

## 主要问题

1. **中｜固定资产池存在后见筛选。** 五只基金按样本结束后仍有连续行情这一条件回顾选取。要求固定名称在全段有报价，遇到个别基金缺失便拒绝面板。代码没有当时可执行的纳入规则或退市清算流程，README 已披露幸存者偏差。`config.yaml:1–8`，`strategy.py:37–57,241–245`，`README.md:41–43`。
2. **中｜分派在除息日开盘即增加可再平衡头寸。** 代码把分派视为当场再投资，隐含资金提前可用，且再投资本身未单独计费。快照也缺少分派公告时间和修订记录，无法逐笔确认开盘时原始金额已经公开。`strategy.py:71–76,89–95,121–127,182–191`，`README.md:27,35–36,43`。
3. **中｜开盘成交和成本采用简化模型。** 用当日开盘价计算各 ETF 的分数份额等价名义金额，假定可按同一组开盘价完成调仓。手续费与滑点均按每笔买入或卖出的名义金额扣减，正式配置分别为 5 和 2 bps。滑点按固定费率从现金扣减，开盘竞价的下单时限、容量及额外冲击未建模。相同假设用于等权基准。`config.yaml:12–14`，`strategy.py:139–166,264–265`，`README.md:26,43`。
4. **低｜行情校验缺少交易日历。** 验证覆盖了边界、日期顺序、唯一性及已有行的价格有效性。若供应商整天漏掉所有标的，程序仍可能把相邻记录视为连续交易日，影响滞后含义及年化。当前快照的各列在已提供的行上均完整，整行缺漏是校验缺口。`strategy.py:37–50,125–127,181–188,220–228`。
5. **低｜论文对应关系可写得更精确。** `flow_gradient` 的 softmax 梯度和伪 Huber 惩罚与式 (9)–(12) 对应。实现将原算法 A1 的收盘成交改为下一交易日开盘，采用含分派的收益相对值与实际仓位的收盘漂移权重。README 已披露主要改动。其中 `tau=0.05` 在论文第 4 节对应零交易费示例，本实现将该设置用于含成本的 ETF 回测。`strategy.py:121–136,183–205`，`README.md:9–11`。[Onflow 修订稿](https://arxiv.org/html/2312.05169)

## 数据与滞后

- **数据来源。** 唯一的行情请求是 `yfinance.download` 对 Yahoo Finance 免费公开日线及分派的读取。缓存命中时读取本地 CSV，快照首行抓取时间与日志一致。正式标的为 SPY、QQQ、IWM、TLT、GLD。BIL 仅进入同日超额收益指标。代码及配置没有 CRSP、WRDS、PERMNO、付费行情、加密资产数据入口、券商 API 或实际发单路径。`strategy.py:53–97,210–225,241–247`，`config.yaml:1–7`，`README.md:24`。[yfinance 项目说明](https://github.com/ranaroussi/yfinance/blob/main/README.md)
- **样本划分。** 样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。2009 年 12 月历史提供首日所需的前收盘。正式路径全段顺序运行，样本外承接期末仓位、队列及模型状态。候选参数分支只传入样本内切片，默认参数由配置直接读取。该样本外是回顾性时间留出。首次查看样本外前冻结配置的说法出自 README，现有日志只能确认本次运行的配置和执行顺序。`config.yaml:8–20`，`strategy.py:172–205,241–274`，`README.md:25,32,37`。[论文首次公开记录](https://arxiv.org/abs/2312.05169v1)
- **价格与可用时间。** 收盘行情在信号日收盘后用于更新，下一交易日开盘才执行该信号。分派按历史除息日并入隔夜收益，适用于开盘前已持有的仓位。拆股归一化价格与分派采用相同缩放时，逐资产收益比率抵消该缩放。历史更正及分派公告时间仍是可用性限制。策略没有财报或宏观数据输入。`strategy.py:83–97,121–127,181–205`，`README.md:34–36`。

## 第二遍：滞后与幸存者偏差

- **逐步复核开盘和收盘。** 初始开盘使用预设等权。其后，日 `t` 先用隔夜相对值更新旧仓，再按队列取出 `t-1` 收盘目标，代码强制检查间隔。开盘后才乘当日的 `Close / Open`，以已实现的当日总回报更新模型，并把新目标排入下一交易日。读入整段数组及计算评价指标均未让未来收益、监督标签或全段拟合结果进入权重及成交。`config.yaml:12`，`strategy.py:121–127,172–205,241–274`。
- **逐步复核缺值和发布时间。** 价格字段缺失会报错，无前向或反向填充报价。`shift(1)` 只取前一条收盘记录，分派的 `fill_value=0.0` 用于新增的资本利得列。成交日的当前分派来自事后快照，按除息日开盘可用处理。缺少公告时间戳，无法排除历史更正或个别分派晚于定量时点才可知。`strategy.py:37–50,71–77,83–97,121–127,181–205`，`README.md:35–36`。
- **逐步复核标的资格。** 发行方资料与缓存首日的报价支持这六只基金在样本前已存在。五只配置标的在样本中有完整的已记录报价，没有样本内退市处理路径。回测直接用基金行情，没有回填今天的指数成分股。按事后连续性选出的固定名单缺少可在样本起点执行的筛选定义。QQQ 在样本初期的代码为 QQQQ，2011-03-23 才改为 QQQ。缓存用现代码串接同一基金历史，实时按字面代码执行需要当时的证券标识映射。`config.yaml:1–8`，`strategy.py:37–57,83–97,241–245`，`README.md:43`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)、[IWM](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf)、[TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf)、[GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld)、[BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[QQQ 招募说明书补充件](https://www.sec.gov/Archives/edgar/data/1067839/000110465912078569/a12-27371_2497.htm)。

## 成交数量检查

**PASS。** 成交日 `d` 的旧仓开盘名义金额由上个收盘头寸乘以 `(Open[d] + Distribution[d]) / Close[d-1]` 得到。`fill_at_open` 用这些金额、已有现金、前一收盘排入队列的目标及两项费率，二分求出有资金覆盖的投资总额，再计算新旧名义金额之差和剩余现金。该次再平衡的份额等价变动由该差额除以 `Open[d]` 得到。当日收盘价和之后的价格均未进入这次定量。`Close[d]` 在成交后用于当日估值和生成下一目标。初始开盘使用预设等权，经过同一个定量函数。`strategy.py:121–127,139–161,172–205`。

## 参数敏感性

- 主要参数为积分时长 `tau=0.05`、惩罚平滑常数 `1e-6`、成交滞后 1 个交易日、手续费 5 bps 和滑点 2 bps。标的池及样本边界亦影响结果。费用总率同时进入惩罚项和成交资金约束。日志的 5 组包含正式配置，4 个变体仅计算样本内结果。`config.yaml:1–20`，`strategy.py:130–161,198–203,246–265`，`codex_rerun_logs/rerun_20261127_190147.log:3–9`。
- 在默认费用下，`tau` 为 0.025、0.05、0.075、0.10 时，样本内 CAGR 约为 11.21%–11.22%，普通 Sharpe 约为 1.1600–1.1607。这组邻近取值下，样本内汇总指标变化很小。手续费和滑点升至 15/6 bps 时，样本内 CAGR 从 11.2135% 降至 10.9833%，普通 Sharpe 从 1.1605 降至 1.1383。压力情景同时改变了实际扣费与权重惩罚，日志无法单独归因。`codex_rerun_logs/rerun_20261127_190147.log:4–9`。
- 样本外普通 Sharpe 为 0.8557、最大回撤为 −25.68%，样本内对应 1.1605 和 −13.06%。全样本 CAGR 较等权基准高约 1.06 bps，普通和超额 Sharpe 均略低。相对等权的收益差很小，费用和成交假设变化可能改变排序。现有日志没有覆盖平滑常数、成交滞后或资产池的敏感性，也没有样本外成本压力或样本外等权基准。审查据此评估脆弱性，沿用正式参数，未增加探测或进行样本外寻优。`strategy.py:246–274`，`codex_rerun_logs/rerun_20261127_190147.log:4–12`。

## 建议

- 把结果作为固定 ETF 池、次日开盘及设定成本下的研究回测入库。保留资产池后见筛选、分派处理及与等权基准收益差很小的说明。
- 若进一步评估稳健性，预先记录资产纳入规则、历史代码映射和参数冻结依据，保留退市及清算事件。以交易所日历校验整行漏报，区分分派公告、除息和实际付款时间，并在相同成本和成交假设下并列报告各期等权基准。
