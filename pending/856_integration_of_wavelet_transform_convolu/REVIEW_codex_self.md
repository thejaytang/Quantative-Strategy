# REVIEW（Codex 自审）— 856_integration_of_wavelet_transform_convolu

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次审查在与编写分开的会话中完成。
- 审查时间：2026-11-28 04:37:20 CET (Europe/Oslo)
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/856_integration_of_wavelet_transform_convolu_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-28 04:28:16 CET（Europe/Oslo）启动，耗时 2 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/856_integration_of_wavelet_transform_convolu_self/codex_rerun_logs/rerun_20261128_042854.log`，SHA-256 为 `475559fe4e97e2d592a072662c729b9c3fe8fd249d7212a4937d269d3b5ad0dc`。本会话复用该官方日志。哈希与 `backtest_results.md:8` 一致，内嵌日志逐字一致。`backtest_results.md:5–7` 记录了作者目录下的命令和日志路径。

## 数字核对

`backtest_results.md:15–31` 与官方复跑日志的 17 行逐字节一致，包括策略、基准、样本内敏感性和 `RESULTS_JSON`。全样本 455 笔模拟成交等于样本内 359 笔加样本外 96 笔，也与 `backtest_results.md:9` 一致。代码在每次调仓中按名义金额实际发生变化且超过数值容差的标的数计笔，换手为买卖名义额之和占成交前净值的比例按 252 个交易日年化（`strategy.py:233–240`、`strategy.py:277–278`）。

```text
IS: {"cagr": 0.2280480927518307, "ann_vol": 0.23201357909551168, "sharpe": 1.0018231367738522, "sharpe_excess": 0.9767516547957794, "max_drawdown": -0.38317624901357483, "total_return": 4.168552956505723, "turnover": 6.540218571407501, "n_trades": 359}
BENCHMARK_IS (initially equal-weight buy and hold): {"cagr": 0.28862767678045365, "ann_vol": 0.22975924863558267, "sharpe": 1.2191481089199394, "sharpe_excess": 1.1937806540461495, "max_drawdown": -0.3003325893370866, "total_return": 6.59595921837862, "turnover": 0.12493709764181216, "n_trades": 4}
OOS: {"cagr": 0.07316327953659663, "ann_vol": 0.2793853667583526, "sharpe": 0.39257801628298145, "sharpe_excess": 0.3052654960499328, "max_drawdown": -0.33985393137967423, "total_return": 0.15103420216559438, "turnover": 6.359347062894774, "n_trades": 96}
BENCHMARK_OOS (initially equal-weight buy and hold): {"cagr": 0.02261978120723085, "ann_vol": 0.2948766598846685, "sharpe": 0.22308029619708514, "sharpe_excess": 0.14028419096605346, "max_drawdown": -0.377593341134039, "total_return": 0.0455655897489855, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.19546819696066864, "ann_vol": 0.24216203337622694, "sharpe": 0.8587376148620744, "sharpe_excess": 0.8194627933494719, "max_drawdown": -0.38317624901357483, "total_return": 4.949181228642185, "turnover": 6.504144873642944, "n_trades": 455}
BENCHMARK_FULL (initially equal-weight buy and hold): {"cagr": 0.23055393441131034, "ann_vol": 0.244131444537726, "sharpe": 0.9722790587643702, "sharpe_excess": 0.9332514026469484, "max_drawdown": -0.37759334113403853, "total_return": 6.94207357987328, "turnover": 0.10001917034098193, "n_trades": 4}
ROBUSTNESS (IS only)
smoothing_sessions=11: {"cagr": 0.2510173636644699, "ann_vol": 0.23132439937855595, "sharpe": 1.0843025764219825, "sharpe_excess": 1.0591613862367844, "max_drawdown": -0.3831762490135745, "total_return": 4.994055157878177, "turnover": 6.394068896817031, "n_trades": 360}
smoothing_sessions=19: {"cagr": 0.2450783894019697, "ann_vol": 0.2308282721393911, "sharpe": 1.0655013022172528, "sharpe_excess": 1.0403137485923244, "max_drawdown": -0.38317624901357505, "total_return": 4.770265510778274, "turnover": 6.463525467163619, "n_trades": 362}
ridge_alpha=12.5: {"cagr": 0.19611520126307358, "ann_vol": 0.22645244937085654, "sharpe": 0.9044007556744976, "sharpe_excess": 0.8786534568793288, "max_drawdown": -0.3831762490135745, "total_return": 3.1867348299705025, "turnover": 6.287045180778409, "n_trades": 358}
ridge_alpha=50.0: {"cagr": 0.25189386366811206, "ann_vol": 0.23248432298763927, "sharpe": 1.0830477691522313, "sharpe_excess": 1.0580321506788282, "max_drawdown": -0.3831762490135743, "total_return": 5.027717814757187, "turnover": 6.495920967058634, "n_trades": 358}
cost_and_slippage_multiplier=2.0: {"cagr": 0.22003933664838926, "ann_vol": 0.2320659608859986, "sharpe": 0.9734441224145431, "sharpe_excess": 0.9483845521534179, "max_drawdown": -0.3843514132040814, "total_return": 3.905100550414316, "turnover": 6.536420643785837, "n_trades": 359}
PARAM_COMBOS_TRIED: 6
STATUS: 已回测
```

样本外策略的 CAGR 和 Sharpe 均高于同池买入持有基准，样本内及全样本均低于该基准。基准在回测首日开盘等权买入后持有，样本外沿用切分前的仓位（`strategy.py:282–288`、`strategy.py:322–324`）。

## 主要问题

1. **严重度 高｜幸存者偏差和事后选股。** `config.yaml:2` 与 `strategy.py:296–303` 将论文事后列出的四只贯穿样本的股票固定用于整个回测，并要求历史行情覆盖全期（`strategy.py:120–132`）。`README.md:49–50` 已披露该限制。结果只描述这个固定股票池，无法代表各期的标普 500 成分股。样本外冻结了模型，股票池和切分仍属于回溯设计。[论文第 5.1 节](https://arxiv.org/html/2507.01973v2#S5.SS1)
2. **严重度 中｜历史快照和执行假设。** `strategy.py:95–112` 在除息日开盘把分派计入原有持仓并按开盘价再投资。`README.md:52–53` 披露了分派到账时间差、GE 分拆及并股的供应商调整口径，以及分数单位和按开盘价基准成交的假设。模拟在观察开盘价后仍按该价基准成交，结果依赖这一约定及固定滑点。当前快照缺少逐时点版本，无法量化历史修订或分拆处理对结果的影响。
3. **严重度 低｜与论文的范围差异已披露。** 论文用可学习小波卷积及重构、DCT 通道注意力和 LSTM 预测下一日价格，并做日频多空。本实现用尾端 Savitzky–Golay、固定 Haar 特征和 Ridge 预测 21 个交易日的开盘到开盘总收益。每月首个开盘把扣费后净值等权分配给预测为正的股票，预测全部非正时持有现金。代码与 README 对此的描述一致，结果应按改编策略解读（`README.md:9–11`、`README.md:51`、`strategy.py:158–179`、`strategy.py:190–217`）。[论文第 3–5 节](https://arxiv.org/html/2507.01973v2)
4. **严重度 低｜策略标识含空格。** `config.yaml:1` 中 `856_` 后有一个空格，`strategy.py:351–353` 原样写入 `RESULTS_JSON`，与目录名及 `backtest_results.md:1` 的标识不同。按目录名匹配结果时会产生键名不一致。

## 数据与滞后

- 数据来自 Yahoo Finance 的免费公开日行情与公司行动。固定配置仅使用 AAPL、AMZN、GE、MSFT 和 BIL。官方复跑使用已有 CSV 快照，代码仅在缺少相应缓存时调用 `yfinance.Ticker.history`。未发现付费 API、CRSP、WRDS、PERMNO、加密货币数据抓取、券商 API 或下单代码（`config.yaml:2–3`、`strategy.py:39–81`、`strategy.py:292–324`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 样本内为 2013-10-01 至 2021-09-30，样本外为 2021-10-01 至 2023-09-29。样本内逐月用滚动窗口拟合，标准化器与 Ridge 只使用标签已成熟的训练行。样本外沿用截止 2021-09-30 的模型，预测特征按信号日更新，组合净值和持仓跨切分点连续（`config.yaml:4–8`、`strategy.py:199–217`、`strategy.py:304–317`、`strategy.py:282–288`）。
- 费用和滑点各 5 bps，按买卖各自名义金额合计单边扣 10 bps。成本进入开盘目标金额和剩余现金的计算。现金余额收益为零，BIL 日收益只用于超额 Sharpe。README 已披露固定滑点和未模拟竞价容量、市场冲击、税费与结算的限制（`config.yaml:9–12`、`strategy.py:221–240`、`strategy.py:264–274`、`strategy.py:282–288`、`strategy.py:310–317`、`README.md:26–28`、`README.md:53`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 日线窗口右端是信号日收盘，滤波在尾端取值，Haar 使用完整历史块。默认滞后一交易日，在月初首个开盘调仓。样本外首笔使用 2021-09-30 收盘信息，于 2021-10-01 开盘成交。训练中最后一行的退出开盘索引为 `train_stop - 1 + label_delay = cutoff`，不晚于拟合截止日，且样本外截止日锁定在切分前。未发现同收盘成交或未成熟标签进入拟合（`strategy.py:158–182`、`strategy.py:186–217`、`strategy.py:249–257`、`config.yaml:10`）。
- **报价与发布时点。** 快照日期严格递增，五份缓存日期一致。代码对缺值、无效报价或日期不一致直接报错，不前填或后填。日内高低价与收盘价在信号日收盘后使用。财报、宏观或其他延迟发布序列没有进入信号。分派按除息日开盘生效，代码没有按公告版本或实际到账日重放公司行动。历史修订造成的时点风险仍在（`strategy.py:95–112`、`strategy.py:115–145`、`strategy.py:158–179`、`README.md:52`）。
- **股票池与 ETF。** 四只股票均有全期历史，名单来自回测结束后公开的论文。代码未重建逐时点指数成分、加入规则或退市股票。完整历史在样本起点不可预知，因而无法把这项事后筛选当成当时可执行的入池规则。BIL 在数据起点前已上市，缓存覆盖到样本末，未见样本内退市或成立前回填，也不进入持仓（`config.yaml:2–8`、`strategy.py:120–145`、`strategy.py:296–303`、`strategy.py:282–288`）。[论文版本历史](https://arxiv.org/abs/2507.01973)，[BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 成交日的总收益开盘计价由前一日总收益收盘值、前收、当日开盘价和当日分派递推（`strategy.py:97–112`）。旧持仓单位乘该开盘计价得到开盘名义金额，再结合现金、滞后的目标权重和成本率求解扣费后的目标金额。每只股票的成交名义金额等于目标金额减原持仓开盘金额，交易单位变动等于该差额除以开盘计价。剩余现金同样由这些开盘金额和扣费算出（`strategy.py:221–240`、`strategy.py:249–256`）。成交日收盘价只在调仓完成后计算收盘净值，净值用于当日收益统计，没有回流到成交数量、名义金额或剩余现金（`strategy.py:257–261`）。

## 参数敏感性

- 主要设定为 60 日特征窗口、15 日二阶尾端平滑、5／21／40 日趋势窗口、4／8／16／32 日 Haar 尺度、756 个信号日的滚动训练窗口、21 日预测期限及 Ridge 系数 25。配置规则为预测值严格大于零才持有、月初开盘等权调仓、滞后一交易日、每边合计 10 bps（`config.yaml:9–21`、`strategy.py:190–217`）。
- 官方日志共列 6 种规格。默认样本内 CAGR 为 22.80%，平滑窗口改为 11 或 19 日分别为 25.10% 和 24.51%。Ridge 系数从默认 25 改为 12.5 或 50 时分别为 19.61% 和 25.19%，最大差约 5.58 个百分点。费用和滑点同时翻倍时为 22.00%。这些单参数试验中，Ridge 对样本内业绩的影响最大。零阈值把连续预测变成持有或空仓，接近零的预测可能因参数微调而切换仓位（`codex_rerun_logs/rerun_20261128_042854.log:3`、`codex_rerun_logs/rerun_20261128_042854.log:9–15`、`strategy.py:215–217`）。
- 官方变体均只评估样本内，未覆盖训练长度、预测期限、阈值、调仓频率或股票池变动。默认规格样本外 CAGR 为 7.32%，低于样本内的 22.80%。这表明不同时段的表现差异明显，现有试验不足以判断这些参数在样本外的稳健性（`strategy.py:333–347`、`codex_rerun_logs/rerun_20261128_042854.log:3–5`）。本会话只复用官方日志，未追加回测或据样本外结果选参。

## 建议

1. 入库时保留「已回测」状态，并注明这是固定四股的回溯研究。若要评估对更大股票池的适用性，先固定以当时信息为依据的入池规则，纳入历史成分变更和退市，并预先确定后续样本及参数。
2. 后续对照逐时点公司行动记录及 GE 分拆持仓处理，核算分派到账和开盘成交假设的影响。统一配置、结果键和目录的策略标识。
