# REVIEW（Codex 自审）— 639_admissible_portfolio_optimization_inform
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-27 19:03:03 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑。本审查会话未再运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/639_admissible_portfolio_optimization_inform_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:57:58 CET（Europe/Oslo），耗时 1 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/639_admissible_portfolio_optimization_inform_self/codex_rerun_logs/rerun_20261127_185804.log`，实算 SHA-256 为 `e7eaeb1782ac29a350c674cda7d747f519013ebcefe3cd16edb0da8f06909aef`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 列的是原目录下的命令和日志路径。审查副本中的 `logs/run_20261127_185758.log` 与官方复跑日志逐字节一致。

## 数字核对

`backtest_results.md:15–34` 的整段日志与官方复跑日志逐字节一致。`RESULTS_JSON` 的样本内、样本外、全样本及全样本等权基准指标与各自的输出行一致。样本内 239 笔、样本外 314 笔，合计 553 笔，与 `backtest_results.md:9` 一致。模拟确实更新仓位并从现金扣除成交费用。每笔指一只基金的单次仓位调整，按成交额超过开盘组合价值的 `1e-8` 计入（`strategy.py:240–273,276–292,410–411`）。

```text
ROBUSTNESS: IS only
ROBUSTNESS default: {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}
ROBUSTNESS estimation_sessions_100: {"cagr": 0.14754441069305546, "ann_vol": 0.18370578928111095, "sharpe": 0.8413639323325726, "sharpe_excess": 0.7765783060200436, "max_drawdown": -0.3001230970510326, "total_return": 0.7331686605907668, "turnover": 9.334236095421575, "n_trades": 238}
ROBUSTNESS estimation_sessions_140: {"cagr": 0.15769223664751886, "ann_vol": 0.18464486154528695, "sharpe": 0.8857379328840607, "sharpe_excess": 0.8211608577513732, "max_drawdown": -0.29798496719492185, "total_return": 0.7952301369098209, "turnover": 6.784632884456358, "n_trades": 226}
ROBUSTNESS diagonal_residual: {"cagr": 0.12471052220931544, "ann_vol": 0.18646618653966093, "sharpe": 0.723822839317331, "sharpe_excess": 0.6598715385577585, "max_drawdown": -0.2976802860955762, "total_return": 0.5994125155429382, "turnover": 8.265308068386629, "n_trades": 237}
ROBUSTNESS higher_cost_and_slippage: {"cagr": 0.11651629028904376, "ann_vol": 0.18670230803289017, "sharpe": 0.6839647474784776, "sharpe_excess": 0.6200928188384731, "max_drawdown": -0.2984205261441224, "total_return": 0.5533535525662276, "turnover": 8.32063742668362, "n_trades": 239}
IS STRATEGY: {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}
IS BENCHMARK (equal_weight_sectors): {"cagr": 0.1180581188380776, "ann_vol": 0.20362255567099838, "sharpe": 0.650651582933967, "sharpe_excess": 0.5920095480855015, "max_drawdown": -0.36662961200227373, "total_return": 0.5619430660149356, "turnover": 0.5374923538908939, "n_trades": 432}
OOS STRATEGY: {"cagr": 0.10860369366238154, "ann_vol": 0.14957075296436909, "sharpe": 0.7642787547686156, "sharpe_excess": 0.5592759320962642, "max_drawdown": -0.17484517851399606, "total_return": 0.6710643999012498, "turnover": 6.879734039219011, "n_trades": 314}
OOS BENCHMARK (equal_weight_sectors): {"cagr": 0.1294449543825258, "ann_vol": 0.14858565787066222, "sharpe": 0.8936702154748404, "sharpe_excess": 0.6871611345866512, "max_drawdown": -0.17012143545312652, "total_return": 0.8334811019878858, "turnover": 0.32320556775592074, "n_trades": 540}
FULL STRATEGY: {"cagr": 0.11625084540956054, "ann_vol": 0.16708412624107996, "sharpe": 0.7420295025252281, "sharpe_excess": 0.6084373716536976, "max_drawdown": -0.29791912544678767, "total_return": 1.6836076524080212, "turnover": 7.522479014222134, "n_trades": 553}
FULL BENCHMARK (equal_weight_sectors): {"cagr": 0.12436149659939333, "ann_vol": 0.1751935193286314, "sharpe": 0.7571818976306975, "sharpe_excess": 0.6297103255185854, "max_drawdown": -0.36662961200227373, "total_return": 1.863793093919424, "turnover": 0.4186020282501374, "n_trades": 972}
SCREENING_DIAGNOSTICS: {"median_max_correlation_before": 0.8684870553609043, "median_max_correlation_after": 0.5651854692376972, "fraction_below_declared_tolerance": 0.0, "median_selected_drivers": 3.0, "median_full_to_diagonal_variance": 0.9844682743048137}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "639_admissible_portfolio_optimization_inform", "data_range": {"start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}, "oos": {"cagr": 0.10860369366238154, "ann_vol": 0.14957075296436909, "sharpe": 0.7642787547686156, "sharpe_excess": 0.5592759320962642, "max_drawdown": -0.17484517851399606, "total_return": 0.6710643999012498, "turnover": 6.879734039219011, "n_trades": 314}, "full": {"cagr": 0.11625084540956054, "ann_vol": 0.16708412624107996, "sharpe": 0.7420295025252281, "sharpe_excess": 0.6084373716536976, "max_drawdown": -0.29791912544678767, "total_return": 1.6836076524080212, "turnover": 7.522479014222134, "n_trades": 553}, "benchmark": {"cagr": 0.12436149659939333, "ann_vol": 0.1751935193286314, "sharpe": 0.7571818976306975, "sharpe_excess": 0.6297103255185854, "max_drawdown": -0.36662961200227373, "total_return": 1.863793093919424, "turnover": 0.4186020282501374, "n_trades": 972}}
```

## 主要问题

1. **中｜残差筛选从未达到设定阈值。** 最大绝对残差相关的中位数从约 0.868 降至 0.565，阈值通过率为 0%。代码在贪心路径上选取能降低缺陷的驱动变量，达到上限或无法继续改善时仍生成仓位。这与 `README.md:9–13` 披露的规则一致。论文第 4.4 节把未达阈值时的最低缺陷组合用作诊断。此处的结果只支持该 ETF 组合和该简化筛选规则下的表现。论文的股票样本、容差校准及最小方差设计，与此处的固定 ETF 篮子、固定阈值及有条件均值预测的优化规格有明确差异（`strategy.py:140–162,185–204,220–236,413–420`，`config.yaml:2,20–31`，官方日志第 16 行）。[论文 v2 第 4.4 节及附录 D](https://arxiv.org/html/2610.00147v2)
2. **中｜样本外落后于同篮子等权。** 默认策略样本外年化复合收益约 10.86%，夏普约 0.764，最大回撤约 −17.48%。等权对应约 12.94%、0.894 和 −17.01%。全样本双边名义换手约为每年 7.52 倍组合价值，等权约 0.42 倍。两者使用相同的开盘执行和收费。样本外是在历史数据上按时间切分的滚动评估（`strategy.py:394–411`，官方日志第 12–15 行）。
3. **低｜开盘成交是简化模型。** 手续费和滑点各 5 bps，对买卖两边的实际变动金额一并扣费，并且计入开盘资金约束。按同一批日线开盘价计算并假设立即成交，允许复权分数份额。代码对开盘流动性、部分成交和额外市场冲击没有单独建模。预测使用收盘到收盘的日收益，其中的隔夜段在首次开盘建仓前已经发生（`config.yaml:32–38`，`strategy.py:223–233,240–273,309–312,340–345`，`README.md:27–28,41`）。
4. **低｜交易日历和归档核对有局限。** 价格校验会拒绝缺失、非正数及乱序报价。若数据商整天漏报全部标的，代码没有外部交易日历来识别，月初开盘和滞后一日均以缓存中的日期行计。样本内截断对照检查汇总指标是否相同，粒度为区间指标。`backtest_results.md:4` 写的审查文件名是 `REVIEW_codex_self.md`，本次交付按任务约定命名为 `REVIEW_OUT.md`（`strategy.py:84–91,340–357,366–368,404–411`）。

## 数据与滞后

- 行情运行路径使用 Yahoo Finance 的免费公开日线，宏观运行路径使用圣路易斯联储的公开 FRED CSV。配置标的为行业 ETF、市场驱动 ETF、VIX 指数与 BIL。VIX 仅用于建模，BIL 仅用于超额夏普。源码和配置未发现 CRSP、WRDS、PERMNO、付费或加密资产数据调用，也未发现经纪商接口或下单路径。`rebalance` 只更新模拟数组和现金（`strategy.py:35–37,63–81,94–106,240–273,306–316,340–361,394–399`，`config.yaml:2–4,10–19`）。[Yahoo Finance 历史报价说明](https://help.yahoo.com/kb/SLN2311.html) · [FRED T10Y2Y](https://fred.stlouisfed.org/series/T10Y2Y/)
- 样本内为 2017-01-03 至 2020-12-31，样本外为 2021-01-04 至 2025-12-31。先连续模拟持仓，再在样本边界切分日回报。替代规格只使用截断样本内输入，默认规格以固定参数滚动重估，官方样本内汇总须与截断结果一致（`config.yaml:5–9`，`README.md:26,35,39`，`strategy.py:349–357,363–411`）。
- FRED 利差按月冻结。每月取距月初至少 14 个日历日且最多 35 日的最近有效观测。本次从缓存重算全部月锚点，摘要与配置一致，并抽核预热首月、样本内外起点、2019 年数据来源切换后的首月及期末附近月份的上月末 ALFRED 存档，所选观测日期和值一致。副本保留摘要，未附逐月版本对照明细。运行时的摘要检查用于锁定锚点，逐月存档比较属于 README 记载的事前整理步骤（`strategy.py:94–129,330–346`，`config.yaml:13–19`，`README.md:25,33`）。[ALFRED T10Y2Y 存档](https://alfred.stlouisfed.org/series?seid=T10Y2Y) · [ALFRED 历史版本说明](https://alfred.stlouisfed.org/help/downloaddata)

## 第二遍：滞后与幸存者偏差

- **前视。** 从月首执行调用逆查，成交日位置为 `fill`，`signal_day = fill - 1`，两段估计切片均在成交日前结束。训练使用前一交易日状态预测下一交易日驱动收益，预测输入最晚为信号日，未见标签泄漏。组合在下一交易日开盘调整，后续收盘只记当日估值。行情缺值被拒绝，`pct_change(fill_method=None)` 禁止收益计算前填补。宏观只沿用本月的滞后锚点，跨月首成交取前一交易日状态。VIX 日线可能晚于 ETF 常规收盘，信号可在前一日各输入到齐后、下一交易日开盘前生成（`config.yaml:33`，`strategy.py:84–91,109–129,207–234,259–273,340–357,394–399`）。[Cboe VIX 指数编制说明](https://cdn.cboe.com/resources/indices/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- **幸存者偏差。** 配置硬编码九只原始 Select Sector SPDR ETF，发行方资料显示均于 1998 年成立，早于预热及交易起点。按首发名单冻结篮子的规则在当时即可执行。后来成立的 XLRE 和 XLC 未被回填，执行路径也未用当前指数成分重建历史。现有数据中未见篮子基金上市前成交或样本内退市。仍有单一发行系列的存续选择及行业重分类局限，且缺少退市后的清算和替换规则。结论适用于该固定篮子（`config.yaml:2,5–9`，`strategy.py:63–91,306–312,340–359,394–399`，`README.md:24,41`）。[State Street 基金成立日期](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf)

## 成交数量检查

**判定通过。** `simulate` 使用 `opening[day]` 进行调仓。已有份额乘当日开盘价，加现金得到开盘组合价值。按开盘价值和目标权重求解扣费后可投资金额，计算目标名义额、相对现仓的成交额和剩余现金，再用当日开盘价将目标名义额换成份额。成交日收盘价在全部数量和费用确定后才进入估值。上一日估值 `previous_value` 只用于日收益计算（`strategy.py:240–256,259–273,340–345`）。

开盘价取自 `auto_adjust=True` 的复权日线。yfinance 利用复权收盘与原收盘的比率把公司行动因子施加到开盘价。对成交时点之后的拆分或分配，同一基金在当时及此前的价格共同比例缩放，复权份额按反比例变化，历史收益比率、开盘持仓市值及成交名义额相抵。数量以复权单位表示。缓存只有复权数据，未逐笔重建原始份额和公司行动现金流（`strategy.py:63–81,240–256,340–345`，`README.md:28,32–34`）。[Yahoo Finance 复权规则](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

- 主要参数包括 240 交易日筛选窗、120 交易日估计窗、5 交易日间隔、最多 3 个驱动变量、残差相关容差 0.30、SPY 20 日波动率、驱动误差协方差半衰期 30 个交易日、岭惩罚 0.25、均值预测权重 0.25、风险厌恶 5、单基金目标上限 35%、按月开盘调仓及 1 交易日信号滞后。另有 FRED 14 至 35 日的月锚点规则及手续费与滑点各 5 bps（`config.yaml:13–38`，`strategy.py:165–204,207–234,345–350`）。
- 官方日志的 5 个规格含默认值。仅按样本内，估计窗 100、120、140 个交易日的年化复合收益分别约 14.75%、12.59%、15.77%，年化双边名义换手约 9.33、8.32、6.78 倍。短幅调整估计窗就改变结果和换手，收益对窗长有明显敏感性。残差对角化后年化复合收益约 12.47%，与默认接近。费用与滑点各翻倍后约 11.65%，低于默认。主要参数中其余阈值、风险厌恶、权重和发布滞后的敏感性缺少对照，不能由这组试验推断（官方日志第 4–9、18 行，`strategy.py:363–392`）。
- 以上参数判断只使用官方日志和代码。本次未新增敏感性回测，未选取替代参数，样本外数字只用于报告默认规格的表现。

## 建议

- 入库时明确标为已回测的固定行业 ETF 组合，注明残差筛选达标率为零和样本外落后于同篮子等权。保留默认规格与官方日志。
- 如需提高后续审查的可复核性，保留月度 ALFRED 对照明细、行情快照摘要和逐次成交审计轨迹，并用交易所日历核对月首与缺失会话。若扩大投资范围，先定义当时可知的纳入、退市和清算规则。
