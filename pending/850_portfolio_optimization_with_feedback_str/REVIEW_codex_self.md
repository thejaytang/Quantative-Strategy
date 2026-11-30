# REVIEW（Codex 自审）— 850_portfolio_optimization_with_feedback_str

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话独立于编写会话，未编写此策略副本。
- 审查时间：2026-11-28 04:27:25 CET（Europe/Oslo）
- 结论：待修
- 复跑：复用编排器的正式复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/850_portfolio_optimization_with_feedback_str_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 04:22:56 CET（Europe/Oslo），耗时 2 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/850_portfolio_optimization_with_feedback_str_self/codex_rerun_logs/rerun_20261128_042317.log`，实算 SHA-256 为 `5fdeea83982ed095e51b418131ba95ec297d72cd8bbddad04d9df54a584273a6`，与 `backtest_results.md:8` 及其内嵌日志一致。`backtest_results.md:5` 和 `backtest_results.md:7` 记录原始运行目录及日志路径，审查副本中的 `logs/run_20261128_042256.log` 与复跑日志逐字节相同。本会话未另外运行策略。

## 数字核对

`backtest_results.md:15` 至第 33 行的完整日志与复跑日志逐字节一致。分期指标与 `RESULTS_JSON` 一致，买入持有的全样本指标也一致。`backtest_results.md:9` 的 34 笔等于样本内 1 笔加样本外 33 笔。`strategy.py:266`、`strategy.py:304` 和 `strategy.py:329` 表明计数来自实际发生的模拟持仓增减，`strategy.py:366` 要求样本内外均有模拟成交。

```
IS: {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
BENCHMARK IS (SPY buy and hold): {"cagr": 0.11955017149808245, "ann_vol": 0.1307678416441909, "sharpe": 0.9292528682976468, "sharpe_excess": 0.8736898464602618, "max_drawdown": -0.19351847234803532, "total_return": 0.9673069684452433, "turnover": 0.16682068894296587, "n_trades": 1}
OOS: {"cagr": 0.12140984263467014, "ann_vol": 0.1986105705623804, "sharpe": 0.6766090628802635, "sharpe_excess": 0.5448256113480433, "max_drawdown": -0.3372273754869103, "total_return": 0.9851634520811741, "turnover": 0.8159949449720578, "n_trades": 33}
BENCHMARK OOS (SPY buy and hold): {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405271021, "sharpe_excess": 0.6531625108342733, "max_drawdown": -0.3372273754869103, "total_return": 1.312174299125271, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.12047900505913645, "ann_vol": 0.16809693591713543, "sharpe": 0.7611369500385047, "sharpe_excess": 0.6617121789668573, "max_drawdown": -0.3372273754869102, "total_return": 2.905425892782147, "turnover": 0.4911927161437182, "n_trades": 34}
BENCHMARK FULL (SPY buy and hold): {"cagr": 0.134836737274719, "ann_vol": 0.17334916291034044, "sharpe": 0.8167456438840828, "sharpe_excess": 0.7203313257029637, "max_drawdown": -0.3372273754869102, "total_return": 3.5487566109291704, "turnover": 0.08346561971632818, "n_trades": 1}
```

## 主要问题

1. **中｜DTB3 的固定滞后提前使用了补录观测。** 复跑所用快照含 2020-08-19 的观测，ALFRED 的 2020-08-24 版本中该日为空，2020-08-25 版本才出现。代码按三联邦工作日把它标记为 2020-08-24 开盘可用，并用于 8 月 24 日开盘至 25 日开盘的计息。H.15 于 8 月 26 日发出补录说明。现金计息和历史情景现金回报共用该序列。此项是待修依据，现有日志无法量化对成交或绩效的影响。见 `data_cache/fred_DTB3_2007-06-01_2025-12-31.csv:3451`、`strategy.py:180`、`strategy.py:204`、`strategy.py:221`、`strategy.py:299`、`README.md:31`。 [ALFRED 8 月 24 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DTB3&cosd=2020-08-17&coed=2020-08-27&vintage_date=2020-08-24) [ALFRED 8 月 25 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DTB3&cosd=2020-08-17&coed=2020-08-27&vintage_date=2020-08-25) [美联储 H.15 公告](https://www.federalreserve.gov/feeds/h15.html)
2. **中｜样本外是回顾性前推检验。** 正式回测为 2014-01-02 至 2025-12-31，样本内截止于 2019-12-31，样本外从 2020-01-02 开始。变体仅在样本内运行。正式配置固定运行，样本外逐月更新已完成情景，跨分割日连续持仓。仓内材料可核对本次执行口径，`README.md:11` 所述首次回测前锁定缺少可核查的预先登记。样本内指标与买入持有逐项相同，样本外年化收益及两种 Sharpe 均低于基准，最大回撤相同至日志精度。见 `config.yaml:6`、`strategy.py:334`、`strategy.py:349`、`README.md:33`、`README.md:47`、`codex_rerun_logs/rerun_20261128_042317.log:10`。
3. **中｜固定存续 ETF 带来事后选择偏差。** SPY 是唯一风险标的，BIL 仅提供超额 Sharpe 的参照。两只基金均能在样本起点按名称识别，研究采用事后固定名单，缺少当时登记的选取依据和清盘处理规则。见 `config.yaml:2`、`strategy.py:137`、`strategy.py:195`、`strategy.py:314`、`README.md:46`。
4. **低｜成本与数据完整性仍有模型限制。** 摩擦按单边佣金 1 bps 加滑点 3 bps、乘以成交名义额计入，买入持有基准同样扣费。分派在除息日开盘按开盘价合成再投资，允许碎股，省略支付日等待、再投资摩擦、税和市场冲击。行情仅检查日期有序、期末覆盖、字段有效及两只 ETF 日期对齐，两个来源若同时缺失同一交易日，月首与滞后会按剩余行计算。见 `config.yaml:13`、`strategy.py:160`、`strategy.py:195`、`strategy.py:256`、`strategy.py:266`、`strategy.py:302`、`strategy.py:362`、`README.md:24`、`README.md:49`。

## 数据与滞后

行情取自 Yahoo Finance 的公开图表接口，`yfinance` 使用 `auto_adjust=False`，模型以开盘、收盘和分派构造总回报，BIL 只进入指标计算。利率取自 FRED 的公开 CSV 接口，DTB3 按国库券贴现口径换算为合成现金利率。取数路径仅这两个免费公开来源，无 CRSP、WRDS、PERMNO、付费 API、加密货币取数、券商 API 或真实下单代码。见 `config.yaml:2`、`strategy.py:68`、`strategy.py:100`、`strategy.py:116`、`strategy.py:167`、`strategy.py:187`、`strategy.py:314`。 [FRED DTB3 序列说明](https://fred.stlouisfed.org/series/DTB3)

代码与 README 在月初开盘执行、佣金与滑点、持仓延续及分派惯例上相符。相较原论文的连续时间模型和以模拟路径训练 ANN 的方法，本实现按月对历史情景一维求根，保留状态反馈与期末效用目标。README 明示其为离散改编并列出省略项。见 `README.md:9`、`README.md:11`、`README.md:24`、`README.md:51`、`strategy.py:213`、`strategy.py:237`。 [原论文第 3、4 节](https://arxiv.org/html/2411.09899v1) [期刊摘要](https://www.sciencedirect.com/science/article/pii/S1544612324012145)

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 从 `main` 重走正式路径。月初成交的 `decision = fill - 1`，状态取到决策日收盘。情景起点后移信号滞后，最后一个训练标签结束于决策日开盘，尺度只由已完成情景的状态计算。行情直接使用历史开收盘，缺失字段报错，开收盘价无前填。价格路径无同日收盘信号、同收盘成交或跨越决策时点的标签。见 `strategy.py:160`、`strategy.py:205`、`strategy.py:213`、`strategy.py:229`、`strategy.py:248`、`strategy.py:359`、`config.yaml:11`。
- **发布和前填。** `ffill` 只沿代码推算的利率可用日期向前沿用旧值，`shift()` 按前一开盘利率结算下一段。问题在可用日期的输入，2020-08-19 补录值通过三日规则进入此前的现金区间。行情和分派也使用事后快照，无逐日版本及分派公告时间。本样本的 SPY 月首成交日无分派记录，除息日开盘再投资仍影响持有期收益。见 `strategy.py:180`、`strategy.py:201`、`strategy.py:299`、`README.md:50`。
- **ETF 与指数成员。** 两只 ETF 的成立日期均早于行情缓存首日 2007-06-01，缓存首末日期覆盖预热与回测期，且两组交易日索引一致。样本内外均使用基金自身行情，无成立前拼接、退市后行情续填或用当前指数成分股重建历史。按当时已知的代码持有 SPY 是可执行的历史规则，研究仍有固定挑选存续基金和缺少退市处理的局限。见 `config.yaml:2`、`config.yaml:6`、`strategy.py:137`、`strategy.py:160`、`strategy.py:195`、`README.md:46`。 [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `strategy.py:295` 读取当日开收盘，`strategy.py:301` 先计入现金利息和按开盘价折算的分派份额，`strategy.py:306` 再将开盘价传入 `trade_at_open`。`strategy.py:266` 以开盘价计量原持仓和组合价值，以滞后目标与摩擦求解成交名义额并按该开盘价换算份额。`strategy.py:307` 才使用当日收盘价做成交后估值，前期估值只用于算收益。名义额、买卖份额及剩余仓位的定价均无成交日收盘价或更晚价格的依赖。DTB3 的信息可得性问题仍见主要问题第 1 项。

## 参数敏感性

主要参数为状态窗 252 个交易日、历史情景窗 1,260 个起点、情景持有期 21 个交易日、风险厌恶 2.0、核带宽 1.0、核权重占比 0.65。执行参数含信号滞后 1 个交易日、DTB3 滞后 3 个联邦工作日及 1／3 bps 佣金／滑点。见 `config.yaml:11`、`strategy.py:213`、`strategy.py:228`、`strategy.py:285`。

正式日志的 7 组含正式配置及 6 个仅在样本内运行的变体。风险厌恶改为 1.5 或 2.5、状态窗改为 210 或 294、核权重占比设为 0，所得指标与正式样本内逐项相同，均仅成交 1 笔。正式样本内和买入持有路径在报告指标上相同。双倍摩擦将样本内 CAGR 从 `0.11955017149808245` 降至 `0.11947548326833046`，仍只有 1 笔，主要反映入场成本。见 `config.yaml:23`、`strategy.py:349`、`codex_rerun_logs/rerun_20261128_042317.log:3`。

样本内变体缺少实际调仓以检验状态反馈。目标可在 0 或 1 的边界饱和，重叠情景可能集中于相同市场阶段，固定 21 日持有期与实际月间隔也有差异。情景窗、持有期、核带宽未覆盖，样本外 33 笔成交对参数与摩擦的敏感性未测。本审查仅据正式日志与源码判断，未新增探针或调参。见 `strategy.py:213`、`strategy.py:228`、`strategy.py:241`、`README.md:48`、`codex_rerun_logs/rerun_20261128_042317.log:12`。

## 建议

1. 按公开 ALFRED 历史版本或可追溯的首次发布时间生成 DTB3 开盘可用序列，补录和修订自实际可用时点生效。用 2020-08-24 至 25 日作回归检查。修正后按原参数生成正式日志并重新核对。 [ALFRED DTB3](https://alfred.stlouisfed.org/series?seid=DTB3)
2. 保留次日开盘信号与数量约束，增加一个只改变成交日收盘价的回归检查，确保当日模拟数量、名义额和剩余份额保持一致。为数据完整性检查加入交易所交易日历。
3. 在改进研究设计时预先记录标的、参数和样本分割，保留买入持有基准。在样本内报告目标权重触及边界的频率、实际调仓和有效情景数，作为解释变体差异的依据。
