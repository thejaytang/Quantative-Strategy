# REVIEW（Codex 自审）— 599_equilibrium_portfolio_selection_under_ut

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写这份策略副本。
- 审查时间：2026-11-27 18:38:38 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-27 18:28:53 CET（Europe/Oslo）执行 `cd /workspace/codex_runs/quant_burn/review_runs/599_equilibrium_portfolio_selection_under_ut_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，耗时 5 秒，退出码 0，已回测。本会话复用该日志。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/599_equilibrium_portfolio_selection_under_ut_self/codex_rerun_logs/rerun_20261127_182902.log`，实算 SHA-256 为 `8447f1972a02d25c40c1a22cf608d0fc502804c913195a319d1058bc9dbf80ed`，与 `backtest_results.md:8` 所记哈希一致，结果数字一致。

## 数字核对

`backtest_results.md:15–29` 的日志引文与复跑日志逐字节相同。日志中策略和基准的分期指标均与 `RESULTS_JSON` 一致，结果摘要所记的全样本 697 笔也一致。代码逐次按开盘净成交名义金额统计，IS 357 笔、OOS 340 笔，均有模拟成交。SPY 基准在首次开盘调仓时买入并跨期持有，OOS 的 0 笔符合该定义（`strategy.py:203–210`、`strategy.py:223–230`、`strategy.py:304–316`）。

```text
ROBUSTNESS_IS_gamma_0.05: {"cagr": 0.05543895466906834, "ann_vol": 0.09778963982471935, "sharpe": 0.6007848568732609, "sharpe_excess": 0.5953829437339861, "max_drawdown": -0.18198313687019874, "total_return": 0.5388135033305237, "turnover": 6.659828177445722, "n_trades": 357}
ROBUSTNESS_IS_gamma_0.20: {"cagr": 0.055244116750424954, "ann_vol": 0.09768397767973266, "sharpe": 0.5994386741301613, "sharpe_excess": 0.5940293683111812, "max_drawdown": -0.1817398381494555, "total_return": 0.5365457831134921, "turnover": 6.660027286303359, "n_trades": 357}
ROBUSTNESS_IS_history_100: {"cagr": 0.04534415150291826, "ann_vol": 0.10229476646990156, "sharpe": 0.4847266840141291, "sharpe_excess": 0.4796131828017066, "max_drawdown": -0.17834029763860448, "total_return": 0.4250991236205648, "turnover": 7.412255048301438, "n_trades": 366}
ROBUSTNESS_IS_history_140: {"cagr": 0.04689690047579931, "ann_vol": 0.09425172623226587, "sharpe": 0.5334896254770704, "sharpe_excess": 0.5280622028357919, "max_drawdown": -0.15216841941729686, "total_return": 0.442096625650066, "turnover": 5.976056504849549, "n_trades": 355}
ROBUSTNESS_IS_double_friction: {"cagr": 0.0518624155652363, "ann_vol": 0.0977351194670002, "sharpe": 0.5663281198497812, "sharpe_excess": 0.5609453509104375, "max_drawdown": -0.18494264393979332, "total_return": 0.49764914827635187, "turnover": 6.6588250805753715, "n_trades": 357}
IS: {"cagr": 0.05537217371500103, "ann_vol": 0.09775200136301948, "sharpe": 0.6003311166828735, "sharpe_excess": 0.5949265513045398, "max_drawdown": -0.18189864862802907, "total_return": 0.538035909670969, "turnover": 6.659994620123811, "n_trades": 357}
BENCHMARK_IS: {"cagr": 0.1360505577797897, "ann_vol": 0.14625005330218732, "sharpe": 0.945659613787284, "sharpe_excess": 0.9414727492644955, "max_drawdown": -0.18605474761493346, "total_return": 1.7702679535193586, "turnover": 0.12512372725708681, "n_trades": 1}
OOS: {"cagr": 0.0848699850854564, "ann_vol": 0.12386400689270513, "sharpe": 0.7202016585699771, "sharpe_excess": 0.5239793444929924, "max_drawdown": -0.2934529178357229, "total_return": 0.9156652098045999, "turnover": 6.092994783630057, "n_trades": 340}
BENCHMARK_OOS: {"cagr": 0.14249977026641525, "ann_vol": 0.19456064929091607, "sharpe": 0.7824200691344192, "sharpe_excess": 0.6574567203854412, "max_drawdown": -0.33717280281106543, "total_return": 1.8953497475152306, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07001210622645093, "ann_vol": 0.11155834635770953, "sharpe": 0.6627718384249961, "sharpe_excess": 0.5515673804798051, "max_drawdown": -0.2934529178357226, "total_return": 1.9463618835868282, "turnover": 6.376635606408866, "n_trades": 697}
BENCHMARK_FULL: {"cagr": 0.1392689978649002, "ann_vol": 0.17207614276678035, "sharpe": 0.8441728171988238, "sharpe_excess": 0.7718728170821396, "max_drawdown": -0.33717280281106543, "total_return": 7.020894619771768, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **严重度 中 · 基金选择有幸存者偏差。** 固定名单使用今天仍可获得完整历史的基金。说明已披露这一限制。缺少按历史时点形成的候选集与退市处理，因此结果仅适用于这一固定篮子（`config.yaml:8–19`、`strategy.py:267–272`、`README.md:33`）。
2. **严重度 中 · OOS 设计的锁定时间缺少记录。** 代码将变体限制在样本内，默认配置的 OOS 仓位与现金承接 IS。现有材料可核对代码分期，未提供研究者首次查看 OOS 前锁定参数、资产名单和状态变量的记录（`config.yaml:2–5`、`strategy.py:256–259`、`strategy.py:280–287`、`strategy.py:296–306`、`README.md:40–42`）。
3. **严重度 低 · 交易日校验可能漏掉整行缺失。** 加载器检查端点、排序和日期间隔。若所有标的在同一交易日缺整行且间隔未超阈值，仍会通过校验，可能顺延该月信号或改变按行计数的情景长度。未发现本次日志有此现象（`strategy.py:96–107`、`strategy.py:169–178`）。
4. **严重度 低 · 开盘执行受模拟假设限制。** 模型假定可按当日开盘价同时定量并成交，以分数复权份额记账，对买卖两侧分别按名义金额计入固定费用与滑点。开盘集合竞价、可成交量、部分成交及随流动性变化的冲击未建模（`strategy.py:193–210`、`strategy.py:221–227`、`README.md:29–31`、`README.md:46`）。
5. **严重度 低 · 复跑路径口径有差异。** `backtest_results.md:5–7` 记录原策略目录下的命令及日志路径，编排器提供的审查复跑在副本目录执行。退出码、耗时、哈希和日志内容一致，按编排器所给记录认定为本次官方复跑。

## 数据与滞后

- 执行入口读取本地缓存，缓存不存在时唯一行情来源为 yfinance 获取的 Yahoo Finance 免费公开日线。副本缓存的抓取时间与日志相同，包含 SPY、EFA、IEF、TLT、GLD、DBC、BIL 和仅作状态输入的 TIP，首末日为 2008-01-02 和 2025-12-31，已有行的开收盘值均为有限正数。代码没有 CRSP、WRDS、PERMNO、加密货币抓取、付费 API、券商接口或下单路径（`data_cache/yfinance_0de6f92d57d88653.csv:1`、`config.yaml:8–20`、`strategy.py:69–117`、`strategy.py:289–312`）。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 每月首个交易日收盘计算目标，默认下一记录交易日开盘执行。状态取 IEF/BIL、TIP/IEF 的相对收盘收益，无宏观统计、财报、成分名单等需额外发布日期或修订时点的输入。BIL 当日收盘收益仅进入事后超额 Sharpe（`strategy.py:166–185`、`strategy.py:231`、`strategy.py:235–249`、`strategy.py:293`、`config.yaml:16–26`）。
- 单边费用 3 bps、滑点 2 bps，按各 ETF 买卖绝对名义金额在调仓预算中扣除，基准首次买入采用相同费率。IS 截至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31。正式模拟连续运行后分段统计，五组变体使用截断至 IS 末日的价格（`config.yaml:2–5`、`config.yaml:31–39`、`strategy.py:64–66`、`strategy.py:193–210`、`strategy.py:256–259`、`strategy.py:296–313`、`README.md:30–32`）。
- 论文用连续时间 BSDE 描述均衡，复跑实现用历史情景、核加权与 SLSQP 解离散单期配置。损失函数与 README 所述目标在符号和常数项调整后等价，仓位约束、成交时点和费率与 README 一致。论文的均衡及误差结论不适用于此实现，README 已明示（`README.md:5–17`、`README.md:27–42`、`strategy.py:120–157`）。[论文原文](https://arxiv.org/html/2511.05861v2)

## 第二遍：滞后与幸存者偏差

- 另行沿缓存、目标和模拟执行路径重读。读取后没有向前填充、回填或插值，缺报价或非正报价会报错。当前状态最多用到信号日收盘。每个情景的收益标签最晚在该收盘结束，历史状态落在对应标签的入场前，核权重与标准化尺度只用该窗口。配置禁止零滞后，模拟只在成交索引读取开盘，收盘列随后用于估值。未发现同收盘成交、未到期标签、填充报价泄漏或需补加的宏观发布日期滞后。历史缓存仍可能包含数据商事后更正（`strategy.py:52–56`、`strategy.py:96–117`、`strategy.py:134–142`、`strategy.py:160–185`、`strategy.py:221–231`、`README.md:37–39`）。
- 发行人资料显示八个标的均在预热起点前已成立，缓存从首个日期起即有其开收盘值。执行代码未用今天的指数成分回填历史，直接使用 ETF 价格。名单在程序里是常量，可在当时交易已上市的这些基金，但代码要求整段历史有效且未实现基金清盘、退市退出或替换。以事后历史完整性选名单的规则无法在当时执行，现有材料也未证明这组名单预先固定（`config.yaml:2–19`、`strategy.py:96–107`、`strategy.py:267–272`、`strategy.py:289–305`、`README.md:33`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[GLD](https://www.ssga.com/us/en/institutional/etfs/spdr-gold-shares-gld)、[DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[iShares 产品目录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)

## 成交数量检查

**PASS。** 模拟先用成交日开盘价乘以前持仓，加现金得到开盘组合价值。求根从该价值扣除按当次开盘名义变化计算的摩擦，目标权重乘扣费后资金得到目标名义金额，除以同一开盘价得到目标份额。成交名义金额是目标金额与原持仓开盘价值之差。成交日的实际收盘涨跌和更晚价格没有进入这三个计算，收盘估值发生在成交之后（`strategy.py:193–210`、`strategy.py:221–229`）。

输入为复权开盘价（`strategy.py:84–91`、`strategy.py:115–117`）。yfinance 用同日 `Adj Close / Close` 提取复权乘数。按 Yahoo 公布的口径，分红乘数用除息前收盘，拆股乘数来自拆股比例。若未来公司行为统一缩放某标的截至成交时的历史价格，其复权份额按倒数缩放，持仓开盘价值、成交名义金额和扣费后资金均不变。这是复权单位换算。缓存只保存复权价，因此本检查没有逐笔复原当时的原始股数或核查数据商的全部历史更正（`README.md:29`、`README.md:39`）。[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py#L2924-L2949)、[Yahoo 复权乘数口径](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

默认参数包括月频、滞后 1 个交易日、21 日情景时域、120 个滚动情景、21 日状态窗口、高斯核带宽 1.0、核权重 0.5、效用系数 ζ 为 1.0、方差惩罚 γ 为 0.1、一般资产上限 35%、BIL 上限 100%，以及费用 3 bps 和滑点 2 bps（`config.yaml:8–39`、`strategy.py:120–148`）。

官方日志共记录 6 组配置，即默认组与五组 IS 变体。按日志四舍五入，默认 IS CAGR 为 5.54%，Sharpe 为 0.600。γ 改为 0.05 和 0.20 时，CAGR 分别为 5.54% 和 5.52%，Sharpe 为 0.601 和 0.599。将情景窗口改为 100 和 140，CAGR 降至 4.53% 和 4.69%，Sharpe 降至 0.485 和 0.533。费用与滑点同时加倍后，CAGR 降至 5.19%，Sharpe 为 0.566。已测设定中，对历史窗口最敏感（`codex_rerun_logs/rerun_20261127_182902.log:3–8`、`codex_rerun_logs/rerun_20261127_182902.log:14`）。

相邻的 21 日情景高度重叠，名义情景数高估独立信息量。核带宽、混合权重、状态及情景时域、ζ、资产上限和调仓频率未在日志中单独扰动，现有证据不足以判断这些维度的稳健性（`strategy.py:134–148`、`strategy.py:166–185`、`config.yaml:34–39`）。本会话未新增回测、敏感性探针或调参。

## 建议

- 保存带时间戳的名单选择依据和参数冻结记录。要把结论推广到更广的 ETF 范围，使用历史时点可获得的基金池并纳入清盘及替代规则。
- 用交易所日历核对缓存完整性。在后续成交研究中，可用独立留存的开盘报价和带生效时点的拆股、分红记录核对实际份额变化，并明确按开盘价同时定量和成交的限制。
- 保留此次默认配置与官方日志。如需增加敏感性检查，优先在 IS 内检查历史窗口和状态核设定。
