# REVIEW（Codex 自审）— 664_dynamic_factor_analysis_of_price_movemen

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:07:21 CET（Europe/Oslo）
- 结论：PASS
- 复跑：按编排器记录，命令为 `cd /workspace/codex_runs/quant_burn/review_runs/664_dynamic_factor_analysis_of_price_movemen_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:03:22 CET 开始，退出码 0，耗时 31 秒，运行状态为已回测。本次复用该官方日志。
- 日志路径：`/workspace/codex_runs/quant_burn/review_runs/664_dynamic_factor_analysis_of_price_movemen_self/codex_rerun_logs/rerun_20261127_190402.log`
- SHA-256：`b6adfd4792dd18afd7bdb5dcbe2740d9bf1db6bb3406fbd15371b50ca684ab5f`，实算值与提交值及 `backtest_results.md:8` 一致。结果文件与官方日志的数字和日志正文一致。`backtest_results.md:5-7` 与日志第 1 行保留原目录路径，工作目录按编排器提供的命令列示。

## 数字核对

`backtest_results.md:15-34` 的完整日志块与官方日志及审查副本里的归档 `logs/run_20261127_190322.log` 逐字节一致。默认策略和 SPY 各区间指标也逐项核对了 `RESULTS_JSON`。正式策略在样本内模拟成交 686 笔，样本外 305 笔，合计 991 笔，与 `backtest_results.md:9` 一致。笔数来自实际模拟的非零买卖条目（`strategy.py:178-195`、`strategy.py:304-311`）。以下为官方日志原文第 5 至 17 行。

```text
ROBUSTNESS (IS only)
  trend_sessions=42 {"cagr": 0.08507277453067363, "ann_vol": 0.17186831684301113, "sharpe": 0.5613327888870889, "sharpe_excess": 0.5369743153384129, "max_drawdown": -0.3377808716980202, "total_return": 1.452592552308679, "turnover": 9.454450962384641, "n_trades": 731}
  trend_sessions=84 {"cagr": 0.10757910118230085, "ann_vol": 0.1730347574086671, "sharpe": 0.6772865754572467, "sharpe_excess": 0.653081070000074, "max_drawdown": -0.3403460050729, "total_return": 2.0732225165322316, "turnover": 7.742622806271151, "n_trades": 693}
  fit_sessions=315 {"cagr": 0.12633620164573434, "ann_vol": 0.17375816400412747, "sharpe": 0.7718450497799272, "sharpe_excess": 0.7477487237583823, "max_drawdown": -0.328656412238561, "total_return": 2.6960120419764295, "turnover": 7.008124036449704, "n_trades": 677}
  combined_one_way_cost_bps=30 {"cagr": 0.0972079733506841, "ann_vol": 0.17331437366171917, "sharpe": 0.6221739729268624, "sharpe_excess": 0.5980808895055743, "max_drawdown": -0.34297742285021504, "total_return": 1.7713978384707438, "turnover": 7.401922510682429, "n_trades": 686}
EM_ITERATION_CAP_HITS: IS=0/132 OOS=0/60 alternate_IS=0/132
PARAM_COMBOS_TRIED: 5
  DEFAULT IS {"cagr": 0.11360579866568843, "ann_vol": 0.17331083539744022, "sharpe": 0.7077983898206336, "sharpe_excess": 0.6836696886546615, "max_drawdown": -0.34034600507756263, "total_return": 2.2620453422117417, "turnover": 7.415908757254479, "n_trades": 686}
  SPY IS {"cagr": 0.13791359881595833, "ann_vol": 0.17253286516036578, "sharpe": 0.8356658433363342, "sharpe_excess": 0.8111820231649368, "max_drawdown": -0.3371726378600284, "total_return": 3.1355587558252465, "turnover": 0.09091666729803242, "n_trades": 1}
  DEFAULT OOS {"cagr": 0.14693945260079544, "ann_vol": 0.15788913228428567, "sharpe": 0.9474725001409673, "sharpe_excess": 0.7532170074925815, "max_drawdown": -0.16205196712045344, "total_return": 0.9793431873775891, "turnover": 6.7272996138889365, "n_trades": 305}
  SPY OOS {"cagr": 0.1439613576409724, "ann_vol": 0.17116057678975788, "sharpe": 0.8713403025356129, "sharpe_excess": 0.6922151174176432, "max_drawdown": -0.24496400799085538, "total_return": 0.953879682933958, "turnover": 0.0, "n_trades": 0}
  DEFAULT FULL {"cagr": 0.12389655726616566, "ann_vol": 0.16863480612343013, "sharpe": 0.7772234556979477, "sharpe_excess": 0.7034478012077435, "max_drawdown": -0.34034600507756263, "total_return": 5.456707225023617, "turnover": 7.2011462137843605, "n_trades": 991}
  SPY FULL {"cagr": 0.13979632736453196, "ann_vol": 0.17208484918506892, "sharpe": 0.8468294502364099, "sharpe_excess": 0.7743727033413821, "max_drawdown": -0.3371726378600284, "total_return": 7.080384230586617, "turnover": 0.06256169278038066, "n_trades": 1}
```

## 主要问题

1. **中｜固定基金池。** 代码回放始终使用九只延续至样本末的基金，未规定基金新设、合并或退市时的纳入、替换和清算。该池可作为当时已公开存在的首批基金固定队列使用，但其结果仅适用于所选队列，存在幸存者与范围选择偏差，README 已披露。`config.yaml:2`、`strategy.py:49-63`、`strategy.py:235-240`、`README.md:25-30`。
2. **中｜历史留出期与规格冻结。** 样本内为 2010–2020 年，样本外为 2021–2025 年。代码只在样本内评估变体，正式运行使用配置中的默认参数，样本外沿用年末仓位并逐月滚动更新。README 披露为历史回放，材料未提供在样本外起点之前冻结该规格的记录。默认策略的年化收益和 Sharpe 在样本内及全样本均低于 SPY，样本外均高于 SPY，年化收益优势较小。`config.yaml:6-8`、`strategy.py:226-232`、`strategy.py:283-309`、`README.md:26`、官方日志第 12 至 17 行。
3. **低｜整场行情缺失可绕过校验。** 现有校验可拒绝单元格缺价、重复日期和非正值，日期序列未与交易所日历比对。若所有标的同一交易日整行缺失，窗口和次日开盘调仓会按剩余记录推进。此为代码边界，现有证据未显示官方数字受此影响。`strategy.py:49-63`、`strategy.py:102-111`。
4. **低｜复现证据。** README 记录了截断及收盘价扰动自检，官方日志只打印规则摘要，未附这些试验的指标或断言输出。本次以前向数据依赖与成交路径的代码复读为依据。另有 `float_precision` 弃用警告，官方退出码为 0。`README.md:34-36`、`strategy.py:74`、`strategy.py:319-320`、官方日志第 1 至 2、18 行。

来源口径与 README 的核心描述相符。原论文在菲律宾个股上解释共同收益，并把因子用于 GDP 临近预测，双因子规格含 VAR(2) 和特有误差 AR(5)。本代码保留共同部分和双因子 VAR(2)，改用白噪声特有误差、滚动 EM 和滤波状态，对美国行业 ETF 排序并模拟月度配置。这些改动已有说明。`README.md:5-20`、`strategy.py:126-159`。 [原论文第 4 至 5 节](https://arxiv.org/html/2510.15938v1)

## 数据与滞后

- 行情只来自 yfinance 所使用的免费公开 Yahoo Finance 日线，或同一来源的本地缓存。标的为九只行业 ETF、SPY 与 BIL。缓存表头与配置一致，所存日期递增，开收盘价格均为有限正数。代码没有 CRSP、WRDS、PERMNO、付费源、加密资产取数、券商接口或实际下单代码。`strategy.py:35-40`、`strategy.py:49-99`、`strategy.py:235-240`、`config.yaml:2-4`。 [yfinance 数据源说明](https://github.com/ranaroussi/yfinance)
- 月末收盘收益进入信号，成交至少等到下一交易日开盘。策略输入仅为市场行情，无宏观、基本面或指数成分数据的公告滞后需要额外处理。BIL 只在事后计算超额 Sharpe。历史缓存不记录逐条行情的首次发布时间或修订时间。`config.yaml:9`、`strategy.py:102-111`、`strategy.py:124-146`、`strategy.py:205-219`、`strategy.py:266-280`。
- 单边名义额计交易成本 5 bp 和滑点 5 bp，合计 10 bp。卖出从实收扣除，买入把费用计入资金约束，SPY 使用同一费率。README 说明固定滑点、开盘价和零碎份额假设，以及流动性冲击、税负和分红再投资时点的限制。`config.yaml:10-11`、`strategy.py:181-195`、`strategy.py:250-253`、`strategy.py:304-309`、`README.md:27-29`、`README.md:41`。

## 第二遍：滞后与幸存者偏差

- **时点。** 单独沿取数、月末排程、模型、目标权重和成交依赖复读。配置和校验要求至少滞后一场，拟合及标准化只用评分段之前的训练数据，评分最多读到信号日收盘且只取滤波状态。拟合目标是同期行业收益的共同结构，无未来收益标签。行情缺值会被拒绝，收益显式禁用填充。开盘处理之后才按当日收盘估值。第二遍未发现新增的同收盘成交、填值或标签前视。`strategy.py:49-63`、`strategy.py:102-161`、`strategy.py:172-200`、`strategy.py:255-256`、`strategy.py:269-278`。
- **复权。** `auto_adjust` 给同日开收乘同一因子。对同一基金用相邻比值时，晚于取值两端的拆股或分红所带来的共同尺度相消。按 Yahoo 公开算法，跨除息日的差异取决于已生效的公司行动和前收。复权总回报仍近似分红到账及再投资，缓存也无法追溯历史修订。`strategy.py:82-85`、`strategy.py:174`、`strategy.py:198`、`strategy.py:270`。 [yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · [Yahoo 复权规则](https://help.yahoo.com/kb/SLN28256.html)
- **基金池。** 九只基金在预热前均已开始运作，历史申报已列出同一组代码，因而当时可以事先固定这组基金。代码使用 ETF 自身历史行情，无后来指数成分回填或上市前代理价。配置固定原始九只，样本中后来成立的 XLRE 和 XLC 未纳入，也无退市处理。该实现仍有固定幸存基金队列的局限，今日行业划分不可视作整个历史期的覆盖口径。`config.yaml:2-5`、`strategy.py:66-88`、`strategy.py:235-240`、`strategy.py:269-271`、`README.md:30`。 [基金历史申报](https://www.sec.gov/Archives/edgar/data/1064641/000095013504002995/b50474stnvcsr.txt) · [XLRE 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**通过（PASS）。** 模拟以美元记录仓位和成交名义额。前收仓位先按成交日开盘价与前收之比更新，开盘市值乘预先形成的目标权重，减去已有开盘仓位，即得拟成交名义额。卖出、计费、按可用现金缩减买单及最终持仓均在开盘处理。等效份额以该开盘价换算。成交日收盘价在名义额、成本、份数所对应的仓位及成交笔数确定之后才用于估值，也没有以后价格参与定量。`strategy.py:164-195`、`strategy.py:197-201`。

## 参数敏感性

默认是月末信号、滞后一场开盘、252 日拟合、84 日滤波、63 日趋势、两因子 VAR(2)、四只等权。EM 上限 250、容差 0.00001，单边总成本 10 bp。配置中的四个变体只跑样本内，正式输出保持默认规格。`config.yaml:9-24`、`strategy.py:283-305`。

- 官方日志中，样本内默认年化收益为 11.36%、Sharpe 为 0.708。趋势缩短至 42 日时降至 8.51% 和 0.561，且换手上升。延长至 84 日时为 10.76% 和 0.677。拟合窗口延至 315 日时为 12.63% 和 0.772，仍低于同期 SPY 的 13.79% 和 0.836。单边总成本提高到 30 bp 时降至 9.72% 和 0.622。窗口和成本变动足以明显改变表现。以上均为官方日志第 6 至 9、12 至 13 行的四舍五入值。
- 官方日志第 10 行显示各组 EM 触顶次数均为零。已测变体覆盖有限，未覆盖滤波段长度、因子数及阶数、持仓数、成交滞后或参数交互，对样本外的小幅相对年化收益优势不能作稳健性推断。本次只使用官方日志和代码判断，未另跑探针或用样本外结果选参。

## 建议

- 保留默认规格与官方结果。记录原始九只基金队列的历史定义。如以后扩展到完整行业池，预先写明新设基金的预热和纳入规则，以及合并、退市时的处理。
- 后续将行情日期与交易所日历对照，并随日志保存规格冻结日期、代码与配置摘要、缓存摘要以及成交日收盘扰动的比较输出。若研究样本外的相对表现，先在样本内锁定规格，再用独立留出期评估。
