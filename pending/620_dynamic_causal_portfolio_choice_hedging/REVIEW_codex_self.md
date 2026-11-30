# REVIEW（Codex 自审）— 620_dynamic_causal_portfolio_choice_hedging

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-27 18:38:34 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-27 18:29:09 CET（Europe/Oslo）在字节副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/620_dynamic_causal_portfolio_choice_hedging_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 12 秒。日志路径 `/workspace/codex_runs/quant_burn/review_runs/620_dynamic_causal_portfolio_choice_hedging_self/codex_rerun_logs/rerun_20261127_182930.log`，实算 SHA-256 为 `1bedcc16fd5eb0a1716bf02216a27cb4ad5705c39953e41147b01c60b70f6bd5`，与 `backtest_results.md:8` 一致。结果文件第 5–7 行登记的是原目录命令和日志路径，日志副本和结果文件中的日志正文逐字节一致。本会话复用这次正式复跑，未另跑全样本。

## 数字核对

`backtest_results.md:15–33` 与 `codex_rerun_logs/rerun_20261127_182930.log:1–19` 逐字节一致，涵盖样本内变体、策略与等权基准各区间指标及汇总 JSON。样本内外分别有 670 和 668 笔模拟成交，合计 1338 笔，与 `backtest_results.md:9` 一致。`strategy.py:194–206` 按实际模拟买卖金额统计超过数值容差的 ETF 成交，`strategy.py:250–251` 汇总成交次数和按年换算的双边换手率。以下为日志第 10–15 行原文。

```text
IS STRATEGY: {"cagr": 0.06006389192101702, "ann_vol": 0.07594094697400822, "sharpe": 0.8061497556499249, "sharpe_excess": 0.7990311364234369, "max_drawdown": -0.1316192900578642, "total_return": 0.593509885693279, "turnover": 0.7734474616742153, "n_trades": 670}
IS EQUAL-WEIGHT BENCHMARK: {"cagr": 0.06243917311094083, "ann_vol": 0.10814934127162469, "sharpe": 0.6141850897540062, "sharpe_excess": 0.6088931329824345, "max_drawdown": -0.17789399968423714, "total_return": 0.622256255526513, "turnover": 0.45014557096678204, "n_trades": 672}
OOS STRATEGY: {"cagr": 0.060070268236348756, "ann_vol": 0.10027247866322266, "sharpe": 0.6320761298495, "sharpe_excess": 0.3898049506008207, "max_drawdown": -0.2299580855475477, "total_return": 0.5928488289556899, "turnover": 0.9657352530248543, "n_trades": 668}
OOS EQUAL-WEIGHT BENCHMARK: {"cagr": 0.07800373323944965, "ann_vol": 0.12128108403171746, "sharpe": 0.6803018079598433, "sharpe_excess": 0.4799375709932538, "max_drawdown": -0.23661835720594515, "total_return": 0.8210207371029594, "turnover": 0.3186038504753049, "n_trades": 672}
FULL STRATEGY: {"cagr": 0.060067078489316916, "ann_vol": 0.08892564974087439, "sharpe": 0.7005770712005329, "sharpe_excess": 0.5611079015412576, "max_drawdown": -0.22995808554754948, "total_return": 1.5382203553558376, "turnover": 0.8695435721131156, "n_trades": 1338}
FULL EQUAL-WEIGHT BENCHMARK: {"cagr": 0.07018928988597795, "ann_vol": 0.11488653831397899, "sharpe": 0.6481327653777111, "sharpe_excess": 0.5399928303739836, "max_drawdown": -0.23661835720594537, "total_return": 1.9541622822087978, "turnover": 0.3844074000154002, "n_trades": 1344}
```

## 主要问题

1. **严重度 中｜资产池事后选择。** `config.yaml:2–7` 固定了今天仍存续的投资和因子基金，`strategy.py:33–45` 要求保留的交易日有完整报价，缺少历史基金准入、替换和清盘处理。等权基准共用该资产池，比较仍受同一选择条件约束。`README.md:41` 已披露幸存者偏差。
2. **严重度 中｜旋转叠加缺少样本外静态对照。** `config.yaml:34–35` 的 `static_only` 仅在 `strategy.py:275–290` 的样本内运行。样本外，正式策略波动率和最大回撤低于月度等权，年化收益、夏普和超额夏普也低于等权（复跑日志第 12–13 行）。这个对照无法量化旋转叠加相对于静态风险组合的样本外贡献。`config.yaml:9–12` 与 `strategy.py:292–309` 的切分和跨期持仓延续符合 `README.md:31,35,41`。整段历史早于论文公开，样本外属于回溯性的时序切分。
3. **严重度 低｜交易日历依赖事后收盘记录。** `strategy.py:33–35,165–170` 先按 SPY 收盘非空保留日期，再以相邻日期跨月识别月末。若实际开市但数据商整日缺行，缺行可能挪动信号或成交日。本地缓存中 ETF 必需报价均为有限正值，未见有 SPY 开盘却缺 SPY 收盘的行。识别整日缺行需要独立交易所日历。
4. **严重度 低｜旋转回看参数缺少下界。** `strategy.py:178–186,259–267` 检查了因子与执行滞后下界，但未限制 `rotation_lag_sessions`。若误填负值，旧拟合的截止日会晚于当前拟合，偏移足够大时可跨过信号日。正式配置为正值（`config.yaml:20`），该问题未触发。

`strategy.py:94–162` 与 `README.md:11–17,21–22` 的滚动多元回归、受限静态组合与旋转叠加描述一致。论文的连续时间控制和合成实验提供机制参考，ETF 实现采用同期市场代理、滚动载荷和二次优化，README 已交代因果识别边界。`README.md:37` 所列扰动测试只见文字记载，正式日志第 16 行是 `strategy.py:313–314` 固定输出的自查摘要。 [论文第 3、5 节](https://arxiv.org/html/2607.06702v1) · [作者实验代码](https://github.com/AlejandroRodriguezDominguez/Dynamic-Causal-Portfolio-Choice-Manifold-Hedging-and-the-Geometry-of-Information) · [Quantopian 滚动回归源码](https://raw.githubusercontent.com/quantopian/pyfolio/master/pyfolio/timeseries.py)

## 数据与滞后

- `strategy.py:63–91` 的行情入口只有 Yahoo Finance 的免费公开报价和对应本地缓存。`config.yaml:2–7` 所列数据为 ETF 及两个美国国债收益率指数，`strategy.py:191–226,269–298` 的成交完全在本地模拟。代码路径无 CRSP、WRDS、PERMNO、付费行情、加密资产取数、经纪商接口或外部发单。 [yfinance 数据来源说明](https://github.com/ranaroussi/yfinance/blob/main/README.md) · [Yahoo Finance 美债收益率报价](https://finance.yahoo.com/markets/bonds/)
- `strategy.py:47–60,173–187` 使用国债利差变化和 ETF 收益差作因子，回归输入最晚到信号日前一交易日收盘。市场代理避开了按观察期错配宏观统计发布日期的问题。缓存只有交易日期和整批抓取时间（`strategy.py:72–76,83–90`），一天缓冲是可用性假设，逐条首发时间和供应商历史纠错无法从缓存重建。
- `config.yaml:16–17` 与 `README.md:30,41` 明示每笔成交额扣 3 基点费用和 5 基点滑点。`strategy.py:191–206,261,292–298` 对买卖两侧扣减，先卖后买，买单按可用资金同比缩减，剩余现金不计息。等权使用相同摩擦。模型采用分数总回报份额和比例滑点，容量、市场冲击、交易税及开盘滑点波动均未计入。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独重读执行链 `strategy.py:33–60,94–106,165–187,216–225,259–266`。以月末信号日为 `t`，窗口截止于 `t−1`，旧载荷截止更早，成交在 `t+1` 开盘。同期收益和因子只在已截断的窗口内去均值、标准化和拟合，未见未来标签或同日收盘信号按同一收盘价成交。ETF 收益禁用隐式填充，收益率缺口使依赖该点的差分退出拟合，未见前填或后填。`strategy.py:81–84,218–223` 使用同一复权体系的价格比例，共同乘到历史价格的后续复权系数在比例中抵消。以交易日标签加滞后处理报价可用性，交易日历风险见主要问题第 3 项。 [yfinance 复权实现](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py)
- **幸存者偏差。** `config.yaml:2–7` 和 `strategy.py:30–45,63–76` 直接使用固定基金代码，没有读取当前或历史指数成分后回填选股。所选 ETF 从预热开始就有必需报价，较晚成立的投资或参考基金也在预热前成立，未见上市前价格填补。整个回测区间未遇到所选基金退市，程序遇到其报价缺失会中止，未建模清盘款、退出或替代基金。固定名单可以在当时下达，但没有同期入选记录或可逐期执行的筛选规则来证明当时会选中同一批存续基金。 [Invesco DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [iShares HYG](https://www.ishares.com/us/products/239565/HYG) · [iShares IEI](https://www.ishares.com/us/products/239455/ishares-3-7-year-treasury-bond-etf-iei) · [State Street BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 对成交日 `d`，`strategy.py:216–222` 用 `Open[d] / Close[d−1]` 把旧持仓从前收市值换算为当日开盘市值。`strategy.py:193–201` 以开盘组合价值乘目标权重，减去旧持仓开盘市值确定买卖金额，再用卖出净额、费用和现金确定实买金额。代码记的是开盘美元金额，等价份额以成交金额除以当日开盘价确定。当日收盘价只在 `strategy.py:223–225` 中用于成交后估值和记录收益。给定交易日历和开盘报价，改动成交日收盘价不会改变该笔成交金额、份额或现金余量。

## 参数敏感性

- 正式配置为月度再平衡、因子和执行各滞后 1 个交易日、回归窗口 252 个完整样本、载荷比较间隔 21 个交易日、对冲强度 1.0、等权收缩惩罚 0.25、单项权重上限 40%，单边费用和滑点分别为 3、5 基点（`config.yaml:13–23`、`strategy.py:109–162,165–187`）。
- 正式日志的 7 组配置包括默认值和 6 个仅限样本内的变体（复跑日志第 3–10、17 行，`strategy.py:275–295`）。窗口改为 210 或 294 时，样本内超额夏普约为 0.7993 和 0.8030，最大回撤约为 −12.65% 和 −14.14%，年化双边换手约为 87.54% 和 71.14%。风险路径和换手比超额夏普更敏感。
- 正式配置与关闭叠加的样本内超额夏普约为 0.7990 和 0.7980，年化双边换手约为 77.34% 和 69.94%。强度从 0.5 到 1.5 时，超额夏普变化很小，换手由约 72.64% 升至 83.06%。费用和滑点同翻倍后，超额夏普降至约 0.7909。旋转叠加的样本内增益很薄，额外换手相对明显（复跑日志第 6–10 行）。
- 正式日志未单独扰动载荷比较间隔、收缩惩罚、权重上限、调仓频率、滞后或资产池。其敏感性仍未量化。本会话只使用正式日志及代码，无额外探测或参数重选。

## 建议

- 将本次结果用于固定资产池的历史研究。若要评估旋转叠加的增量，先锁定参数与比较口径，再在新的评估区间预先登记静态对照。若要扩大资产池结论，使用当时可知的名单和退市处理。
- 用历史交易所日历驱动月末和开盘排程，把行情缺失作为独立数据异常处理，并给旋转比较间隔增加正整数校验。
