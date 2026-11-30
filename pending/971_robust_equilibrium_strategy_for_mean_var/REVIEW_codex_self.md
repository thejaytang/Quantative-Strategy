# REVIEW（Codex 自审）— 971_robust_equilibrium_strategy_for_mean_var

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写受审策略副本。
- 审查时间：2026-11-28 16:16:31 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方重跑，本会话未另跑回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/971_robust_equilibrium_strategy_for_mean_var_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-28 16:13:05 CET（Europe/Oslo）开始，耗时 2 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/971_robust_equilibrium_strategy_for_mean_var_self/codex_rerun_logs/rerun_20261128_161325.log`。本会话计算的 SHA-256 为 `17e383ccd4d7d8841a7a17707322c76d4d53aabe94a6953a1f3d756f08258a8b`，与 `backtest_results.md:8` 一致，日志内容逐行一致。

## 数字核对

`backtest_results.md:15–31` 的内嵌日志与官方日志逐字一致。同目录归档副本 `logs/run_20261128_161305.log` 与官方日志字节一致。`backtest_results.md:9` 的全样本 201 笔与 `FULL` 和 `RESULTS_JSON` 一致，样本内 84 笔、样本外 117 笔。201 笔中有 76 笔风险 ETF 成交，其余为 BIL 成交。代码按名义持仓的有效变动计数，且官方流程在风险 ETF 成交为零时会报错（`strategy.py:227–233`、`strategy.py:263–264`、`strategy.py:353–356`）。样本外策略的 CAGR 与相对 BIL 的超额夏普均低于同一执行规则下的等权基准。

```text
ROBUSTNESS (IS only)
  confidence=0.9 {"cagr": 0.02627282945070042, "ann_vol": 0.0558009502370959, "sharpe": 0.4927023975465648, "sharpe_excess": 0.4802399851795953, "max_drawdown": -0.08555829270171189, "total_return": 0.2625000348026798, "turnover": 4.051558310226637, "n_trades": 116}
  confidence=0.975 {"cagr": 0.0037577619181881072, "ann_vol": 0.015251819571614166, "sharpe": 0.25354024719144946, "sharpe_excess": 0.2115608661411593, "max_drawdown": -0.04353911264265076, "total_return": 0.03428650422905832, "turnover": 1.3489629448885196, "n_trades": 63}
  execution_cost_multiplier=2 {"cagr": 0.008992433606478833, "ann_vol": 0.03239407229660868, "sharpe": 0.29256520067746444, "sharpe_excess": 0.2715036607744437, "max_drawdown": -0.06688787918577466, "total_return": 0.08378940427571924, "turnover": 2.721212671021111, "n_trades": 84}
IS: {"cagr": 0.01036662828929602, "ann_vol": 0.032358194483180586, "sharpe": 0.3349158739518646, "sharpe_excess": 0.31409113492764695, "max_drawdown": -0.06670046888933145, "total_return": 0.09712880785211953, "turnover": 2.72186782249035, "n_trades": 84}
BENCHMARK IS (monthly equal weight): {"cagr": 0.14352425529736101, "ann_vol": 0.12210357337820617, "sharpe": 1.1596940164125378, "sharpe_excess": 1.1518430703268905, "max_drawdown": -0.21694030458178648, "total_return": 2.338220581156915, "turnover": 0.38899203879012495, "n_trades": 432}
OOS: {"cagr": 0.035104262292511956, "ann_vol": 0.03686242392976807, "sharpe": 0.9545985161011018, "sharpe_excess": 0.29717565735161544, "max_drawdown": -0.10150243720719343, "total_return": 0.3169687556976948, "turnover": 2.063587728441721, "n_trades": 117}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.10313067108336793, "ann_vol": 0.1594395541580444, "sharpe": 0.6955930651586527, "sharpe_excess": 0.5431403768442734, "max_drawdown": -0.29730778001483193, "total_return": 1.1886176885233968, "turnover": 0.288631107545663, "n_trades": 384}
FULL: {"cagr": 0.02192620703508652, "ann_vol": 0.03455413267424499, "sharpe": 0.6450686389690674, "sharpe_excess": 0.30495440655239375, "max_drawdown": -0.10150243720719321, "total_return": 0.4448843609170978, "turnover": 2.4122791253126623, "n_trades": 201}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.12434617723401842, "ann_vol": 0.14088670896355507, "sharpe": 0.9026093346952772, "sharpe_excess": 0.8180968021073339, "max_drawdown": -0.2973077800148325, "total_return": 6.3060886121128625, "turnover": 0.3417923585439573, "n_trades": 816}
RISKY_ETF_TRADES: 76
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "971_robust_equilibrium_strategy_for_mean_var", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.01036662828929602, "ann_vol": 0.032358194483180586, "sharpe": 0.3349158739518646, "sharpe_excess": 0.31409113492764695, "max_drawdown": -0.06670046888933145, "total_return": 0.09712880785211953, "turnover": 2.72186782249035, "n_trades": 84}, "oos": {"cagr": 0.035104262292511956, "ann_vol": 0.03686242392976807, "sharpe": 0.9545985161011018, "sharpe_excess": 0.29717565735161544, "max_drawdown": -0.10150243720719343, "total_return": 0.3169687556976948, "turnover": 2.063587728441721, "n_trades": 117}, "full": {"cagr": 0.02192620703508652, "ann_vol": 0.03455413267424499, "sharpe": 0.6450686389690674, "sharpe_excess": 0.30495440655239375, "max_drawdown": -0.10150243720719321, "total_return": 0.4448843609170978, "turnover": 2.4122791253126623, "n_trades": 201}, "benchmark": {"cagr": 0.12434617723401842, "ann_vol": 0.14088670896355507, "sharpe": 0.9026093346952772, "sharpe_excess": 0.8180968021073339, "max_drawdown": -0.2973077800148325, "total_return": 6.3060886121128625, "turnover": 0.3417923585439573, "n_trades": 816}}
```

## 主要问题

1. **中｜固定 ETF 池有幸存者偏差。** `config.yaml:2–4`、`strategy.py:126–133`、`strategy.py:305–307`、`README.md:46–47`。池子事后选定，且实现要求各基金覆盖回测区间并共享交易日序列。基金若中途退市，代码会因覆盖或对齐失败而中止，缺少退市清算及替换规则。结果只适用于这组存续基金，样本外日期切分无法消除选池偏差。
2. **中｜执行成本有披露，现金与撮合简化仍影响实盘可比性。** `config.yaml:9–10`、`strategy.py:212–233`、`strategy.py:247`、`strategy.py:263–268`、`README.md:24`、`README.md:49–50`。佣金 2 bps、滑点 3 bps，按买卖成交名义金额之和扣减，包含 BIL。滑点体现为固定费用扣减。模型假设整批交易按日线开盘价成交，允许零碎份额，省略市场冲击、盘口深度和交收约束。分配在除息日收盘即进入现金，若真实到账晚于下一次调仓，模拟可能提前使用这笔资金。
3. **低｜交易日完整性校验有缺口。** `strategy.py:122–142`。实现核对首尾覆盖、日期排序和各 ETF 日期一致性。若数据源对所有基金漏掉同一个内部交易日，这些校验仍会通过，可能顺延月初成交或把跨多日收益计入单个观察期。此次未发现该情形影响正式结果。
4. **低｜运行路径记载有差异。** `backtest_results.md:5–8` 记录原目录下的命令和归档日志路径。本审查按编排器提供的副本路径记录官方重跑，两份日志字节及 SHA-256 一致。

论文第 3.1 节给出连续时间终值对数收益的闭式均衡，第 3.2 节允许出现空头。代码保留 `0.5 + λ` 的方差惩罚，对滚动估计的区间做纯多头、有预算约束的月度优化。README 已披露这一近似及未求解连续时间均衡的范围（`strategy.py:159–209`、`README.md:9–11`、`README.md:48`）。[论文第 3.1–3.2 节](https://arxiv.org/pdf/2305.07166#page=9)

## 数据与滞后

- 唯一行情来源为 Yahoo Finance 免费公开图表端点。代码通过 yfinance 读取 SPY、QQQ、IWM、TLT、BIL 日线及分配数据，缓存已存在时读取本地 CSV。审查范围内未见付费接口、CRSP、WRDS、PERMNO、加密货币数据抓取、券商接口或下单路径（`config.yaml:2–3`、`strategy.py:40–103`、`strategy.py:236–273`、`strategy.py:328–368`）。
- 样本内为 2009-01-02 至 2017-12-29，配置切分日为 2017-12-31。样本外为 2018-01-02 至 2025-12-31。费用和置信水平变体均在样本内停止，正式配置只运行一条贯穿样本内外的路径，分界处延续持仓和现金。结果按日期切分，样本外估计继续使用当时已有的滚动历史。可核对代码中的隔离，历史参数和资产选择仍属回溯设计（`config.yaml:4–18`、`strategy.py:296–302`、`strategy.py:333–348`、`README.md:23`、`README.md:41–47`）。

## 第二遍：滞后与幸存者偏差

- **前视。** 重新沿行情到成交的路径检查。月初开盘调仓时，滚动窗口止于 `day - lag`，默认止于上一交易日收盘。输入是已完成日线和按除息日记录的分配数据，无未来收益标签、居中窗口、向前或向后填充报价，也无宏观或财报发布日期需另行滞后。代码禁用价格修复和自动股息复权，拒绝缺失开收盘价。拆分统一单位在比率中抵消，BIL 的拆分相邻报价连续。当日收盘及当日分配均在本次开盘成交后使用。审查材料仅含一次 Yahoo 取数快照，历史修订和分配记录的首次发布时间无法逐日追溯（`config.yaml:8`、`strategy.py:78–83`、`strategy.py:122–156`、`strategy.py:250–270`、`data_cache/BIL_20070601_20251231_raw_daily.csv:2647–2648`、`README.md:39–40`、`README.md:50`）。
- **幸存者偏差。** 五只基金在预热开始前均已成立并上市，缓存从预热首日即有报价，未见发行前回填或样本期内退市。执行路径直接使用 ETF 自身历史价格，未用今天的指数成分回建历史，也未按事后成分名单换池。固定名单本身可以在当时执行，但没有当时形成这份名单的筛选记录，完整覆盖全期的要求也无法在起点预知（`config.yaml:2–7`、`strategy.py:75–83`、`strategy.py:122–133`、`strategy.py:305–307`、`README.md:46`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ](https://www.invesco.com/qqq-etf/en/about.html) · [IWM](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf) · [TLT](https://www.ishares.com/us/products/239454/TLT) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日先以“当日开盘价 ÷ 上一交易日收盘价”把旧仓从昨收名义金额换算成开盘名义金额，再加开盘前现金。`rebalance` 用这笔资金、滞后目标权重和费率解出扣费后可用本金，据此确定各 ETF（含 BIL）的目标开盘名义仓位、成交额及剩余现金。若换算为份额，净成交量是开盘名义仓位的差额除以当日开盘价。当日收盘价只在调仓完成后经“收盘价 ÷ 开盘价”进入估值，成交金额、份额和剩余仓位均不依赖成交日收盘价或之后的价格（`strategy.py:144–147`、`strategy.py:212–233`、`strategy.py:250–269`）。

## 参数敏感性

- 主要参数为 252 个交易日的估计窗口、95% 的边际置信水平、风险厌恶系数 2.0、相关性压力 0.15，以及月初调仓、1 个交易日的信号滞后和合计 5 bps 的执行费用（`config.yaml:8–18`、`strategy.py:159–186`、`strategy.py:247–263`）。所有资产的漂移下界均非正时，权重直接落到全仓 BIL。置信水平同时改变漂移下界与波动率区间，因此参数变化可能改变风险资产是否入仓。
- 官方样本内日志显示，置信水平 90%、95%、97.5% 对应 CAGR 约 2.63%、1.04%、0.38%，成交笔数依次为 116、84、63。费用翻倍后，默认模型的样本内 CAGR 约降至 0.90%，成交仍为 84 笔。置信水平明显影响收益、波动和交易活跃度，费用也会侵蚀本已较薄的收益（`codex_rerun_logs/rerun_20261128_161325.log:3–7`）。
- 官方日志仅包含置信水平和费用的单因素样本内比较。窗口长度、风险厌恶、相关性压力和调仓时点的敏感性仍无实测依据。边际区间的名义置信度也不代表联合覆盖率（`strategy.py:166–183`、`strategy.py:333–343`、`README.md:47`）。本审查仅用了官方日志与代码，未另做探测或用样本外结果选参。

## 建议

保留默认参数和已回测记录，并将结果解释限定在这组 ETF 及当前成本假设内。后续如需检验能否推广到事前可选的 ETF 池，可用有时间戳的资格规则处理上市、停牌与退市，按真实到账日约束可用现金，并事先限定新增敏感性检验的样本内范围。运行记录宜统一标注执行目录和日志归档位置。
