# REVIEW（Codex 自审）— 723_kendall_correlation_coefficients_for_por

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略。
- 审查时间：2026-11-27 19:32:41 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器提供的官方复跑。本会话未运行策略。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/723_kendall_correlation_coefficients_for_por_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:29:20 CET（Europe/Oslo），耗时 14 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/723_kendall_correlation_coefficients_for_por_self/codex_rerun_logs/rerun_20261127_192943.log`。实测 SHA-256 为 `8f0feabcb4cba280e5233ed34b0fc80cd498c378ec627533b848a275b3054dfc`，与 `backtest_results.md:8` 一致。报告第 5、7 行记录原路径，编排器提供的是审查副本路径。开始时间、耗时、退出码及日志内容一致。

## 数字核对

`backtest_results.md:15–30` 的整个日志块与官方复跑日志逐字一致。正式策略和等权基准各区间的指标行均与 `RESULTS_JSON` 对应字段一致。正式策略样本内和样本外分别有 1470、1289 笔模拟成交，合计 2759 笔，与 `backtest_results.md:9` 一致。模拟先更新持仓和现金，再按 ETF 统计换手占比高于阈值的实际变动。若任一区间无成交，程序会报错。见 `strategy.py:225–245`、`strategy.py:248–262`、`strategy.py:365–367`。

```text
DATA_FETCHED_AT: 2026-11-27T18:23:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized OHLC; forward total-return indices with ex-date distributions reinvested at the open
ROBUSTNESS: IS only
Kendall ICVC, 45 sessions: {"cagr": 0.038964054483565214, "ann_vol": 0.032245099697967655, "sharpe": 1.2016348103918135, "sharpe_excess": 1.1789865148619698, "max_drawdown": -0.05784728788632543, "total_return": 0.3570834474911788, "turnover": 5.23252329574571, "n_trades": 1561}
Kendall ICVC, 75 sessions: {"cagr": 0.03922927068291959, "ann_vol": 0.031256388545559066, "sharpe": 1.2468075331597508, "sharpe_excess": 1.222377239085692, "max_drawdown": -0.0622141963815489, "total_return": 0.35985317277182927, "turnover": 3.83625855220847, "n_trades": 1456}
Pearson ICVC: {"cagr": 0.0399065000622425, "ann_vol": 0.031403783102478496, "sharpe": 1.2618493605515984, "sharpe_excess": 1.2376719868969097, "max_drawdown": -0.05924759254685874, "total_return": 0.366948112317794, "turnover": 4.377716155415142, "n_trades": 1456}
Kendall ICVC, 2x cost and slippage: {"cagr": 0.036036142974926966, "ann_vol": 0.03164924479552101, "sharpe": 1.134474593313763, "sharpe_excess": 1.1114037823439173, "max_drawdown": -0.06015677956476617, "total_return": 0.32683285373863913, "turnover": 4.329614626141928, "n_trades": 1470}
DEFAULT IS: {"cagr": 0.04053327539598173, "ann_vol": 0.031590678384760346, "sharpe": 1.273646755173211, "sharpe_excess": 1.2493571055859132, "max_drawdown": -0.059615919835720455, "total_return": 0.373543306755719, "turnover": 4.330565803893689, "n_trades": 1470}
DEFAULT OOS: {"cagr": 0.030702190652525774, "ann_vol": 0.042188116773205074, "sharpe": 0.7379983566168296, "sharpe_excess": 0.16237756962750113, "max_drawdown": -0.12391741724025351, "total_return": 0.27293144060282626, "turnover": 3.1016917718444605, "n_trades": 1289}
DEFAULT FULL: {"cagr": 0.035608510294647955, "ann_vol": 0.03726186620383976, "sharpe": 0.9577438853774672, "sharpe_excess": 0.6237288272153123, "max_drawdown": -0.12391741724025351, "total_return": 0.748426460198909, "turnover": 3.716434174059942, "n_trades": 2759}
BENCHMARK IS: {"cagr": 0.08120996784204682, "ann_vol": 0.10160984694504323, "sharpe": 0.8193955808456779, "sharpe_excess": 0.8132591049455706, "max_drawdown": -0.13599323101145655, "total_return": 0.8658496096725667, "turnover": 0.4420373925038657, "n_trades": 2688}
BENCHMARK OOS: {"cagr": 0.09034094334152143, "ann_vol": 0.12587116796851813, "sharpe": 0.7505141024974255, "sharpe_excess": 0.5574547472997526, "max_drawdown": -0.2612205037259815, "total_return": 0.99412914244093, "turnover": 0.35789239848992876, "n_trades": 2688}
BENCHMARK FULL: {"cagr": 0.08576358790768324, "ann_vol": 0.11436588859216029, "sharpe": 0.7769850657275283, "sharpe_excess": 0.6682096348494437, "max_drawdown": -0.2612205037259817, "total_return": 2.720745082060065, "turnover": 0.3999858062806979, "n_trades": 5376}
PARAM_COMBOS_TRIED: 5
BACKTEST_STATUS: 已回测
```

## 主要问题

1. **中｜固定幸存基金名单。** 回测从预热期起使用同一份名单，缺少回测起点时的成文选取规则或留档。对历史上清盘的基金没有覆盖，估计结果只适用于这组事后可观察的基金。等权基准共用名单。见 `config.yaml:3–7`、`strategy.py:297–303`、`strategy.py:360–364`、`README.md:41`。
2. **中｜历史数据版本与开盘假设。** 缓存只有整批抓取时间。除息日分配在当日开盘按总回报口径立即再投资，早于实际现金到账。同一组开盘报价既用于确定数量也用于模拟成交，固定滑点未随标的流动性或成交额变化。缺少逐事件公告时间，无法逐笔确认历史数据何时公开以及是否曾被修订。见 `strategy.py:61–73`、`strategy.py:99–105`、`strategy.py:122–134`、`strategy.py:225–245`、`README.md:25`、`README.md:31–32`、`README.md:41`。
3. **中｜基准只能衡量组合层面的差异。** 样本外正式策略的年化波动低于等权基准，年化收益、普通夏普和超额夏普也低于等权。等权对照同时改变了权重目标和风险暴露。Pearson ICVC 只在样本内比较，现有日志不足以把样本外的降波动归因于 Kendall 估计。见 `strategy.py:347–364`、`codex_rerun_logs/rerun_20261127_192943.log:6–12`。
4. **低｜结果标识多了一个空格。** `config.yaml:1` 的策略标识在 `723_` 后有一个空格。该标识也出现在 `README.md:1` 和日志的 `RESULTS_JSON`。按目录名精确匹配的入库程序可能漏配。标识在指标算完后才写入输出，不参与模拟。见 `strategy.py:365–383`、`codex_rerun_logs/rerun_20261127_192943.log:16`。

## 数据与滞后

- 唯一行情来源为 Yahoo Finance 的免费公开日线和公司行动，通过 `yfinance.download` 获取或读取本地缓存。资产池为 28 只上市基金及交易所交易产品，BIL 仅作超额夏普参考。执行路径没有 CRSP、WRDS、PERMNO、付费数据接口、加密货币抓取、券商接口或真实下单代码。见 `config.yaml:3–7`、`strategy.py:40–41`、`strategy.py:53–81`、`strategy.py:129–135`、`strategy.py:225–262`、`strategy.py:265–278`。[yfinance 官方文档](https://ranaroussi.github.io/yfinance/)
- 上月最后一个交易日收盘为信号截止点，默认在本月第一个交易日开盘成交。佣金和滑点各 5 bp，买卖各按成交额合计扣 10 bp，费用进入预算求解和现金结算。现金不计息，持仓使用分数单位。代码与 README 的执行说明一致。见 `config.yaml:15–19`、`strategy.py:206–245`、`strategy.py:310–316`、`README.md:24–26`、`README.md:30`。
- 日志记录样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。敏感性模拟截止于样本内。正式策略延续仓位到样本外，按相同配置继续滚动估计。程序在本次运行中未用样本外指标选参。该切分是回溯性的，所引论文的首版公开于 2024 年，代码和报告未提供 2018 年前已冻结该策略设计的证据。见 `strategy.py:214–222`、`strategy.py:336–365`、`codex_rerun_logs/rerun_20261127_192943.log:16`。[论文首版](https://arxiv.org/abs/2410.17366v1)
- 论文第五节支持 Kendall 方向、折外投影方差与保序谱清洗的实现思路。论文股票实证使用 1,000 个交易日训练窗口、60 个交易日测试区间及最小预期收益约束。本实现采用 60 个交易日训练窗口、月调仓、只做多和单标的 25% 上限。README 已交代这是对最小方差分支的 ETF 改编。见 `strategy.py:138–203`、`config.yaml:15–24`、`README.md:7–11`。[论文第五节](https://arxiv.org/html/2410.17366#S5)

## 第二遍：滞后与幸存者偏差

- **前视路径。** 再沿调仓日程、目标权重、开盘成交和收盘估值追踪。成交行与信号行相差 `lag_sessions`，配置要求至少一日。目标权重切片止于信号日收盘。ICVC 留出折在该历史窗口内，均值和列尺度仅用训练折拟合。未发现同日收盘信号在当日收盘成交、未来收益标签或整段样本统计混入历史权重。成交日收盘只进入成交后估值和之后的信号。见 `strategy.py:144–150`、`strategy.py:168–183`、`strategy.py:206–222`、`strategy.py:248–260`、`strategy.py:315–316`。
- **缺失行情与披露。** 开盘和收盘价不前填或后填，缺失或非正价格会报错。仅资本利得分配缺失值按零处理。未来拆股的共同缩放在报价和分配同比例归一化时会从历史比率中抵消。策略不使用财报、宏观指标或历史指数成分文件，未发现这些数据的披露滞后被跳过。公司行动按除息日生效，历史公告时点及供应商事后修订仍无法从缓存重建。见 `strategy.py:61–95`、`strategy.py:109–134`、`README.md:31–32`。
- **基金存续与入选规则。** 缓存中配置内每只标的从 2009-01-02 起均有有效开盘价和收盘价，持续至样本末日。未发现样本开始后才上市的入选标的被提前使用。代码没有成分股名单回填，也没有基金成立后加入、停牌或清盘退出及结算的规则。固定名单当时可否依据同样标准选出无法确认，有完整历史的已选基金不能代表当时全部候选。见 `config.yaml:3–13`、`strategy.py:75–95`、`strategy.py:297–303`、`README.md:41`。

## 成交数量检查

**PASS。** 成交日 `f` 使用 `open_index[f]`，其值为前一日收盘总回报指数乘以 `(当日开盘价 + 当日除息分配) / 前一日收盘价`。程序先用该开盘指数给旧仓定值，再用开盘权益、既定目标权重和费用求解目标净资产与买卖名义额。现金约束后的买卖差额也按同一开盘指数换算成分数单位。成交数量、名义额及残余仓位均不依赖成交日收盘或更晚价格。成交日收盘指数在成交返回后才用于估值。见 `strategy.py:122–128`、`strategy.py:225–245`、`strategy.py:248–260`。

## 参数敏感性

- 主参数为 60 个交易日回看、10 折 Kendall ICVC、只做多且单标的上限 25%、每月调仓、滞后 1 个交易日及成本和滑点各 5 bp。资产池也固定。官方日志包含 5 套配置，即正式配置和 4 项仅样本内的对照。以下仅使用官方日志，未追加探针或调参。见 `config.yaml:3–7`、`config.yaml:15–28`、`strategy.py:347–358`、`codex_rerun_logs/rerun_20261127_192943.log:3–8`、`codex_rerun_logs/rerun_20261127_192943.log:14`。
- 45、60、75 日窗口的样本内普通夏普约为 1.202、1.274、1.247，年化收益约为 3.90%、4.05%、3.92%，这组窗口的收益和夏普变化有限。年化双边换手约为 5.23、4.33、3.84 倍，执行负担对窗口更敏感。60 日 Pearson ICVC 的样本内普通夏普约为 1.262，接近 Kendall 默认值。两项摩擦各加倍后，年化收益约为 3.60%，普通夏普降至约 1.134，说明净表现对成本假设有实质敏感性。见 `codex_rerun_logs/rerun_20261127_192943.log:4–8`。
- 默认 60 日分成 10 折后，每折仅 6 个观测用于估算留出方差，谱估计有抽样噪声。日志未改变折数、权重上限、调仓频率、滞后或资产池，也无多因素交互检验。正式策略超额夏普由样本内约 1.249 降至样本外约 0.162，两个时期的表现差距较大，现有对照无法将这项变化归因于某个参数。见 `strategy.py:168–182`、`strategy.py:347–358`、`codex_rerun_logs/rerun_20261127_192943.log:8–9`。

## 建议

1. 入库时注明这是固定基金名单的历史模拟，并以原日志及其哈希保留回测凭据。后续统一结果标识与目录名。
2. 如需拓展研究，在新的评估前冻结可按当时信息重建的基金入选规则，纳入成立、停牌和清盘处理。对分配事件留存公告、除息及付款时间，量化同一开盘定量和成交的假设。
3. 下一轮先在样本内预设同约束的 Pearson 或普通协方差最小方差对照及开盘成本压力情景，再用未参与选择的后续区间评估。
