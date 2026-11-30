# REVIEW（Codex 自审）— 425_boosting_stock_price_prediction_with_ant

- 审查人：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写策略副本，复跑由编排器在字节副本中执行。
- 审查时间：2026-11-27 07:31:40 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/425_boosting_stock_price_prediction_with_ant_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 07:21:56（Europe/Oslo），退出码 0，耗时 59 秒，已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/425_boosting_stock_price_prediction_with_ant_self/codex_rerun_logs/rerun_20261127_072156.log`，实测 SHA-256 为 `0159e9a679c776d6338eda335a69fdb05b7fd7bee85e8fa9a30c2fcaae6df888`。复跑日志与 `backtest_results.md` 内嵌日志逐字节一致。

## 数字核对

`backtest_results.md:9,15–29` 的全样本交易笔数和整段日志（含完整精度的 `RESULTS_JSON`）均相符。策略样本内 1,548 笔、样本外 1,111 笔，共 2,659 笔模拟 ETF 买卖，笔数按各标的非零模拟成交额计入。SPY 基准只有首日买入的一笔。策略样本外年化收益率为 8.05%，同期 SPY 为 15.03%，策略最大回撤也更深。

```
DATA_FETCHED_AT: 2026-11-27T06:16:10+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close (total-return basis)
PARAM_COMBOS_TRIED: 3
SELECTED_TREE_DEPTH: 2
Strategy
         cagr  ann_vol   sharpe  sharpe_excess  max_drawdown  total_return   turnover  n_trades
is   0.107985 0.127343 0.869193       0.827319     -0.212929      1.266669  57.708558      1548
oos  0.080535 0.206128 0.479430       0.352446     -0.347282      0.589640  83.368879      1111
full 0.096138 0.165729 0.637200       0.551126     -0.347282      2.603188 141.077437      2659
Benchmark (SPY)
         cagr  ann_vol   sharpe  sharpe_excess  max_drawdown  total_return  turnover  n_trades
is   0.145382 0.127941 1.125280       1.083337     -0.193489      1.954152  0.999001         1
oos  0.150343 0.207443 0.779324       0.653094     -0.337173      1.312058  0.000000         0
full 0.147505 0.166693 0.909174       0.823514     -0.337173      5.830172  0.999001         1
RESULTS_JSON: {"strategy": "425_boosting_stock_price_prediction_with_ant", "data_range": {"start": "2012-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.10798523911524538, "ann_vol": 0.12734272582262957, "sharpe": 0.8691933852048546, "sharpe_excess": 0.8273191156146488, "max_drawdown": -0.2129286951139543, "total_return": 1.266669425151313, "turnover": 57.70855791508035, "n_trades": 1548}, "oos": {"cagr": 0.08053487188126573, "ann_vol": 0.20612843567345215, "sharpe": 0.479429941485404, "sharpe_excess": 0.3524464693090574, "max_drawdown": -0.3472815816201187, "total_return": 0.5896399732397859, "turnover": 83.36887876134759, "n_trades": 1111}, "full": {"cagr": 0.09613753858552077, "ann_vol": 0.1657290498328426, "sharpe": 0.6371998000953549, "sharpe_excess": 0.551126326891797, "max_drawdown": -0.3472815816201186, "total_return": 2.6031883243409766, "turnover": 141.0774366764279, "n_trades": 2659}, "benchmark": {"name": "SPY", "cagr": 0.1475052819783509, "ann_vol": 0.1666930207982683, "sharpe": 0.9091744364445304, "sharpe_excess": 0.82351412811706, "max_drawdown": -0.33717252250853635, "total_return": 5.830171516920917, "turnover": 0.999000999000999, "n_trades": 1, "is": {"cagr": 0.14538189579401983, "ann_vol": 0.12794128916309835, "sharpe": 1.1252797772999898, "sharpe_excess": 1.0833365710455005, "max_drawdown": -0.19348927005236582, "total_return": 1.9541521882495974, "turnover": 0.999000999000999, "n_trades": 1}, "oos": {"cagr": 0.1503430591830961, "ann_vol": 0.20744347365739646, "sharpe": 0.7793243967483465, "sharpe_excess": 0.6530937409926574, "max_drawdown": -0.337172522508536, "total_return": 1.3120581072595177, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1475052819783509, "ann_vol": 0.1666930207982683, "sharpe": 0.9091744364445304, "sharpe_excess": 0.82351412811706, "max_drawdown": -0.33717252250853635, "total_return": 5.830171516920917, "turnover": 0.999000999000999, "n_trades": 1}}}
```

## 主要问题

1. **中｜宏观数据历史修订和发布时点**（`strategy.py:74–105,119–124`，`config.yaml:15–20`，`README.md:36`）。程序用下载时的 FRED 历史版本叠加固定滞后，逐期的实际发布时间和历史版本均未保留。后续修订可能被回填到过去的信号中，晚于缓冲的发布也可能被提前使用。本次未逐期比对历史版本，无法量化对结果的影响。[圣路易斯联储 ALFRED 说明](https://alfred.stlouisfed.org/help)
2. **中｜ETF 名单存在事后选择**（`config.yaml:2–4`，`README.md:36`）。四只股票 ETF 按今天仍存续的基金固定选取，文档已披露。样本覆盖这些基金的完整回测区间，结论仍受基金存续、名单选择和持仓重叠影响。
3. **中｜样本内收益包含事后选参**（`strategy.py:201–235`，`README.md:25–26`）。各周拟合仅使用截至信号日收盘已完成的标签，但用截至 2018 年底的预测误差选深度后，将该深度对应的历史预测计入 2012–2018 年收益。2019 年使用选定深度逐周扩窗，以 2019 年末的数据最终拟合。2020–2025 年的预测使用冻结模型，样本外净值承接 2019 年末仓位。
4. **低｜调整成交滞后可能使调仓跨越样本分界**（`strategy.py:193–197,235,244,297–301,313–315`）。预测按信号日期分段，绩效按账本日期分段。当前设置下，2019-12-30 信号于 2019-12-31 成交，首笔样本外信号于 2020-01-06 生成、2020-01-07 成交。若将滞后设为两日，2019-12-30 的信号会在 2020-01-02 成交，样本外账本会计入这笔由样本内模型决定的调仓及其费用。
5. **低｜日志时间字段取自缓存修改时间**（`strategy.py:71,95,138,329–334`，`README.md:24`）。`DATA_FETCHED_AT` 取六份缓存文件中最晚的修改时间。副本现有缓存的时间与日志吻合，但复制或重写缓存可能改变该值，文档中的获取时间表述不够精确。
6. **低｜审查文件名引用不一致**（`backtest_results.md:4`）。结果文档引用 `REVIEW_codex_self.md`，本任务指定的交付文件为 `REVIEW_OUT.md`。

## 数据与滞后

- **来源**（`strategy.py:20,36–54,74–95,248–272`，`config.yaml:2–4,15–20`）。代码只使用免费公开的 Yahoo Finance（经 `yfinance` 获取 SPY、QQQ、IWM、DIA、BIL 的复权收盘价与成交量）及 FRED 公共 CSV。复跑使用现有缓存。代码无 CRSP、WRDS 或 PERMNO 依赖，无加密货币拉取、付费接口、券商连接或实盘下单代码。模拟器中的 `orders` 是日期到目标权重的内存映射。
- **信号与成交**（`strategy.py:141–148,155–177,201–216,238–271,312–315`，`config.yaml:11–14`，`README.md:30`）。每周首个交易日收盘后用当日量价生成信号，在下一交易日收盘成交。首笔为 2012-01-03 信号、2012-01-04 成交。标签收益从预定成交收盘起算，到下一次预定成交收盘结束。拟合只读已到期标签，模拟账本先给旧仓位计入当天收益，再换仓。当前设置下不存在收盘信号以同日收盘价成交。
- **宏观对齐**（`strategy.py:98–105,119–137`，`config.yaml:15–20`）。`EFFR`、`DGS1MO`、`DGS3MO` 在观测日后第 7 个自然日起使用，`CPIAUCNS`、`UNRATENSA` 在观测月末后第 62 个自然日起使用，缺值沿用最近可用观测。缓存中 2025 年 10 月的总体 CPI 和失业率均为空，代码不会插入当月观测。远期利率用已进入特征窗口的 1 个月、3 个月国债收益率推算。[BLS CPI 停摆说明](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm) · [BLS 就业调查停摆说明](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm)
- **成本与滑点**（`strategy.py:248–272,316–320,342–346`，`README.md:28–36`）。每次买入或卖出按成交金额扣除 5 个基点成本和 5 个基点滑点，含 BIL 调仓和 SPY 基准首笔买入。换手按买卖两侧成交额相加后除以成交前净值计算，期末按市值计量。参数和扣费顺序与文档一致，固定费率未刻画流动性变化和市场冲击。
- **论文与实现**（`README.md:7–19`，`strategy.py:129–137,151–174,201–235`）。论文正文第 3–4 节支持 README 对原研究的描述。原文以 2017–2019 年筛选的十只标普 500 个股预测价格水平，比较三种树模型，并用实际利率的未来观测代理预期。本实现以四只 ETF、单一决策树、下一持有周总收益和滞后国债曲线代理实现了文档披露的改写。[原论文](https://arxiv.org/pdf/2311.06278)

## 建议

- 使用 ALFRED 或官方发布档案按历史版本和发布时间重建宏观特征，并保留各输入文件的来源、获取时间和哈希。以 2019—2020 年交界为例，检查更长成交滞后下跨期调仓及费用的归属。
- 判断宏观特征是否改善收益预测时，在相同的样本外区间增加纯量价模型和同篮子等权基准，并比较不同滑点下的净收益。
