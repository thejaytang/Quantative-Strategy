# REVIEW（Codex 自审）— 989_forecasting_and_backtesting_gradient_all

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 19:11:16 CET (+0100)，Europe/Oslo
- 结论：PASS
- 复跑：编排器在副本运行 `cd /workspace/codex_runs/quant_burn/review_runs/989_forecasting_and_backtesting_gradient_all_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-28 17:16:37 CET（Europe/Oslo）开始，耗时 2 秒，退出码 0，状态为已回测。日志 `/workspace/codex_runs/quant_burn/review_runs/989_forecasting_and_backtesting_gradient_all_self/codex_rerun_logs/rerun_20261128_171711.log` 的实算 SHA-256 为 `1f4e4e237740f164af41889fe44bfc9a244aae6074422c7f3533baa45274be93`，与 `backtest_results.md:8` 一致。本会话复用该官方日志，未再次运行策略。

## 数字核对

复跑日志与副本内的 `logs/run_20261128_171637.log` 及 `backtest_results.md:15–31` 的日志块逐字节一致。IS、OOS、全期和基准的指标逐项与末行 `RESULTS_JSON` 一致。样本内 756 笔加样本外 864 笔等于全期 1620 笔，与 `backtest_results.md:9` 一致。`backtest_results.md:5–7` 的命令和日志路径记在原目录名下，编排器提供的运行位置和日志副本路径如上。

```text
DATA_FETCHED_AT: 2026-11-28T16:12:06+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close plus cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
IS configured reference 2011-01-03 to 2017-12-29 {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}
IS empirical lookback 378 2011-01-03 to 2017-12-29 {"cagr": 0.12754017026323283, "ann_vol": 0.13397591806084416, "sharpe": 0.9632903300673444, "sharpe_excess": 0.9577866312747766, "max_drawdown": -0.17518903613410364, "total_return": 1.313681335181681, "turnover": 0.5996624987587332, "n_trades": 756}
IS empirical lookback 630 2011-01-03 to 2017-12-29 {"cagr": 0.12947672134837762, "ann_vol": 0.13422122599764355, "sharpe": 0.9745647927280693, "sharpe_excess": 0.9690853033808984, "max_drawdown": -0.1751250458292909, "total_return": 1.3415934787109127, "turnover": 0.549945132118166, "n_trades": 756}
IS empirical shares only 2011-01-03 to 2017-12-29 {"cagr": 0.12734664353928538, "ann_vol": 0.13385831684626598, "sharpe": 0.9627341946823762, "sharpe_excess": 0.9572184156498094, "max_drawdown": -0.17460537490299877, "total_return": 1.3109077078517344, "turnover": 0.5940893659334932, "n_trades": 756}
IS friction x2 2011-01-03 to 2017-12-29 {"cagr": 0.1268937921598543, "ann_vol": 0.13426199725502194, "sharpe": 0.9572500828790611, "sharpe_excess": 0.9517531516291511, "max_drawdown": -0.17604554285906415, "total_return": 1.3044285681463288, "turnover": 0.5865258057898101, "n_trades": 756}
LOOK_AHEAD_CHECK: identical IS weights with prices truncated at the IS end
PARAM_COMBOS_TRIED: 5
EXECUTION: 1 session(s) after signal close at the open, 2 bp costs plus 3 bp slippage per side
COMPOSITION: 180 monthly fits, 0 empirical fallbacks, minimum 13 training exceedances
IS 2011-01-03 to 2017-12-29 {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}
OOS 2018-01-02 to 2025-12-31 {"cagr": 0.11745879787393698, "ann_vol": 0.17825245814042975, "sharpe": 0.7126614078940399, "sharpe_excess": 0.5763307925747041, "max_drawdown": -0.3595664670311731, "total_return": 1.4260244769555892, "turnover": 0.6015736409516794, "n_trades": 864}
FULL 2011-01-03 to 2025-12-31 {"cagr": 0.12200681678944036, "ann_vol": 0.15921385010893285, "sharpe": 0.8031025436095633, "sharpe_excess": 0.7196616366575729, "max_drawdown": -0.3595664670311729, "total_return": 4.602027983394509, "turnover": 0.5947070876494518, "n_trades": 1620}
BENCHMARK monthly equal weight 2011-01-03 to 2025-12-31 {"cagr": 0.12290369357528763, "ann_vol": 0.16468703999566225, "sharpe": 0.7866752039405446, "sharpe_excess": 0.7060141929105975, "max_drawdown": -0.3665910562037936, "total_return": 4.669431084420134, "turnover": 0.34512537004769134, "n_trades": 1620}
RESULTS_JSON: {"strategy": "989_forecasting_and_backtesting_gradient_all", "data_range": ["2011-01-03", "2025-12-31"], "is": {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}, "oos": {"cagr": 0.11745879787393698, "ann_vol": 0.17825245814042975, "sharpe": 0.7126614078940399, "sharpe_excess": 0.5763307925747041, "max_drawdown": -0.3595664670311731, "total_return": 1.4260244769555892, "turnover": 0.6015736409516794, "n_trades": 864}, "full": {"cagr": 0.12200681678944036, "ann_vol": 0.15921385010893285, "sharpe": 0.8031025436095633, "sharpe_excess": 0.7196616366575729, "max_drawdown": -0.3595664670311729, "total_return": 4.602027983394509, "turnover": 0.5947070876494518, "n_trades": 1620}, "benchmark": {"cagr": 0.12290369357528763, "ann_vol": 0.16468703999566225, "sharpe": 0.7866752039405446, "sharpe_excess": 0.7060141929105975, "max_drawdown": -0.3665910562037936, "total_return": 4.669431084420134, "turnover": 0.34512537004769134, "n_trades": 1620}}
```

## 主要问题

1. **中｜固定基金池的选择与幸存者偏差。** `config.yaml:2` 事后列出九只存续行业 ETF。`strategy.py:97–107` 要求每只基金在整份历史面板上都有正且有限的开盘价和收盘价，缺少上市生效、退市清算和替换规则。`README.md:39–40` 已披露池的选择偏差及切分日期是回溯设定的。等权基准承受同样的样本选择。
2. **中｜开盘成交和除息再投资有理想化假设。** 回测观察开盘价后据此定量，并按同一开盘价加固定摩擦模拟成交。除息分配在除息日开盘直接计入原持仓并再投资，早于通常的现金到账，自动再投资环节未单列交易摩擦。`strategy.py:97–112,223–241`；`README.md:24–25,43–44`。
3. **中｜论文的预测检验与这里的配置回测采用不同目标。** 论文对等权股票组合做次日风险预测，用 AR-GARCH 得到 CR.OPT 的总风险预测，再用递归的等距对数比模型估计风险贡献比例，并报告校准和预测比较检验。代码用 ETF 的算术总收益、经验情景和两个共享系数预测等权参考组合的风险贡献，再把比例用于月度逆比例配置。预测标签含成交前的隔夜区间，本次调仓后的新仓位从开盘起算。`README.md:9–13,41–42` 已说明这项改编和缺少校准检验。`strategy.py:115–159,173–214,301–302,343–349`。[论文第 4–5 节](https://arxiv.org/html/2401.11701v2#S4)
4. **低｜完整交易日缺行无法由现有检查识别。** 日期取自行情表，代码检查重复日期、样本两端的覆盖及已出现行的报价。若所有标的恰好同时漏掉月初首个交易日，调仓会排到该月首个有记录的交易日。此项是静态检查发现的边界条件。`strategy.py:86–107,168–170`。
5. **低｜官方输出仅给出全期等权基准。** 日志中的 OOS 收益和风险指标缺少同区间等权基准供直接比较。全期策略 CAGR 低于全期等权，Sharpe 较高，换手也较高。`strategy.py:339–349`；`codex_rerun_logs/rerun_20261128_171711.log:14–16`。

## 数据与滞后

- 唯一行情来源是免费的公开 Yahoo Finance 数据。程序优先读取带原抓取时间的本地 CSV，缓存不存在时才用 `yfinance` 获取同一组 ETF 的日线和分配。缓存表头与官方日志的抓取时间一致。执行路径未使用 CRSP、WRDS、PERMNO、付费接口或加密货币行情，也没有券商接口或实盘下单代码。`config.yaml:2–3`；`strategy.py:40–82,269–301,339–353`。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 当日总收益由前收至今开的含分配收益乘以今开至今收的收益得到。信号使用已结束交易日的收益，前一交易日收盘后的信号在下一交易日开盘成交。BIL 只在事后计算超额 Sharpe，无财报、宏观数据或指数成分发布作为输入。`strategy.py:97–112,192–214,248–258,301–307`；`config.yaml:25`。
- 每边 2 基点佣金和 3 基点滑点合并计入买入支出和卖出回款，资金不足时缩减买入。`n_trades` 统计每只 ETF 的非零模拟买卖，程序更新持仓和现金后继续按盘中收益记值。`README.md:25,44` 的成本口径与代码一致。`config.yaml:26–27`；`strategy.py:223–245,286–294,351–353`。
- 样本内为 2011-01-03 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。稳健性试验只读 IS 及预热收益。正式回测在分割点连续持仓，OOS 允许以已经实现的前序收益滚动拟合系数。代码比较仅保留 IS 收益与全期收益时的全部 IS 目标权重。该比较检验的是加入 OOS 观测是否改变既有权重，输入仍是同一份事后行情快照。`strategy.py:192–208,301–332,339–349`；`README.md:34,40,43`。

## 第二遍：滞后与幸存者偏差

- **前视与标签。** 以成交日为 `t`，默认滞后下预测行索引等于成交日索引，但波动和局部协方差均向后移一行，情景切片右端排除该行。训练切片也排除该行，最新标签为 `t−1` 已实现损失，每个标签与该标签日的事前 VaR 比较。开盘先成交，随后才乘上当日盘中收益。未发现同收盘信号同收盘成交或标签泄漏。`strategy.py:115–135,140–145,192–208,223–243`。
- **报价与发布时间。** 行业 ETF 的缺失或无效开收盘会导致报错，代码未前填或后填报价，也未使用缓存中的 `Adj Close`。分配字段的空值当作零，除息日用当日分配记录。日线按完成时点使用，分配按开盘已知处理。缓存只有统一抓取时间，缺少逐事件首次发布时间和历史修订记录，因而无法核实供应商当时可见的分配版本。`strategy.py:45–53,97–112,248–258`；`README.md:32,43–44`。
- **上市、退市与指数。** 固定名单对应预热前已成立的首批行业 SPDR，缓存中的九只基金均有覆盖预热和评估期的开收盘价，未发现用成立前价格模拟持仓。BIL 在预热期开始后才成立，缺失初段未填充，评估期才要求其收益完整。XLRE 和 XLC 在样本开始后上市，未进入固定池。若把规则定义为在起点锁定首批产品，当时即可得到名单，但材料未提供本回测事先锁定名单的记录，且无法为退市基金建模。策略使用基金自身的历史报价，未以当今指数成分反建历史。`config.yaml:2–9`；`strategy.py:97–112,269–277,296–307`；`README.md:39`。[发行方行业 ETF 资料](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过（PASS）。** 持仓用名义金额表示。成交日先用 `(今开 + 当日分配) / 前收` 把旧持仓从前收记到开盘，再用开盘组合价值乘目标权重，扣除已有的开盘持仓金额，得到待买卖的名义金额。卖出回款和买入预算均在此时计入摩擦，买入缩减量也由这些开盘数据决定。若换算碎股份额，价格基准是今开。今收仅在成交和持仓更新完成后，通过 `今收 / 今开` 计入盘中估值，所以不会反向影响当日成交量。`strategy.py:97–112,218–244`。

## 参数敏感性

- 默认设定包括置信水平 0.975、情景窗口 504 日、评分窗口 1008 日、EWMA 衰减 0.97、局部协方差窗口 7 日及下限 0.000001、风险贡献比例下限乘数 0.10、最少 10 个训练超限样本、岭惩罚 0.02、系数界限 ±1.0、逆比例与等权混合权重 0.50，以及月度调仓、1 个交易日滞后和每边 2 加 3 基点摩擦。`config.yaml:11–31`；`strategy.py:168–170,183–214,286–294`。
- 官方 5 次 IS 设定中，两个窗口变体（378、630 日）的 Sharpe 约为 0.963、0.975，默认约为 0.959。仅用经验贡献比例约为 0.963，摩擦翻倍约为 0.957。上述扰动下表现接近，去掉回归的 IS 表现也接近，日志未显示回归带来明显的 IS 增益。`strategy.py:309–327`；`codex_rerun_logs/rerun_20261128_171711.log:3–10`。
- 全期有 180 次月度拟合、0 次回退，最少窗口含 13 个超限样本，与门槛 10 接近。尾部样本少，窗口或置信水平变化可能改变尾部组成和回退状态。比例下限与混合权重会直接改变集中度。官方日志未覆盖置信水平、EWMA、这些限幅参数或交互扰动，整体稳健性证据有限。本会话只据代码和官方日志判断，未另做试跑或选参。`strategy.py:124–135,183–214`；`codex_rerun_logs/rerun_20261128_171711.log:12`。

## 建议

按本次入库门槛通过，记录为对固定 ETF 池的已回测研究。后续若要将结论推广到行业 ETF 池，先存档按生效日期维护的基金名单、上市退市规则和分配公告，处理退市回款，并核对交易日完整性。报告同区间的 IS 与 OOS 等权基准，另行检验风险贡献预测的校准。新增参数比较限于 IS，保留既有 OOS 结果。
