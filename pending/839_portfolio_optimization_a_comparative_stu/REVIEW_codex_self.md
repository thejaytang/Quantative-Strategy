# REVIEW（Codex 自审）— 839_portfolio_optimization_a_comparative_stu

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写这份策略副本。
- 审查时间：2026-11-28 04:15:03 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器执行 `cd /workspace/codex_runs/quant_burn/review_runs/839_portfolio_optimization_a_comparative_stu_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-28 04:10:29 CET（Europe/Oslo）开始，耗时 1 秒，退出码 0。本会话复用该次官方日志，未再次运行回测。
- 日志路径：`/workspace/codex_runs/quant_burn/review_runs/839_portfolio_optimization_a_comparative_stu_self/codex_rerun_logs/rerun_20261128_041118.log`。实算 SHA-256 为 `829804e7553e6b61db789a300922db473db3da0cb29b9f3f1d19eee0d4661f61`，与给定值及 `backtest_results.md:8` 一致。`backtest_results.md:6` 的开始时间、耗时和退出码与编排器记录一致。

## 数字核对

日志与 `backtest_results.md:15–28` 的代码块及副本内 `logs/run_20261128_041029.log` 逐字节一致。`RESULTS_JSON` 中的样本区间、各期指标和基准均与报告一致，独立打印的指标行也与 JSON 对应字段一致。`backtest_results.md:9` 的全样本 960 笔与日志一致。两种组合的分段笔数与换手加总，以及分段总收益复合后得到的全样本总收益，均与日志相符。

HRP 的 IS 和 OOS 各有 480 笔模拟成交，基准分别为 178 和 154 笔。代码实际更新份额及现金，并按每次调仓发生非零净买卖的标的计数，首次建仓计入。主策略和基准任一统计区间零成交都会令程序报错。见 `strategy.py:252–271`、`strategy.py:286–304`、`strategy.py:395–401`。

```text
DATA_FETCHED_AT: 2026-11-28T03:01:31+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), cash distributions on ex-date, close-to-close total returns for signals
ROBUSTNESS (IS only)
  lookback_210: {"cagr": 0.1452193399223234, "ann_vol": 0.1944854838188437, "sharpe": 0.7952104678739269, "sharpe_excess": 0.743452430467684, "max_drawdown": -0.341270676753646, "total_return": 0.7201039544710419, "turnover": 8.804785312483656, "n_trades": 480}
  lookback_294: {"cagr": 0.15082041802422874, "ann_vol": 0.1948702527459818, "sharpe": 0.819080522565977, "sharpe_excess": 0.767434195704405, "max_drawdown": -0.34369164861439605, "total_return": 0.7540026065263252, "turnover": 5.925810808510347, "n_trades": 480}
  linkage_single: {"cagr": 0.14516440303799372, "ann_vol": 0.19614122565904635, "sharpe": 0.7898788859526829, "sharpe_excess": 0.7385205586502905, "max_drawdown": -0.3442351190386044, "total_return": 0.7197739203918943, "turnover": 11.607822050241484, "n_trades": 480}
  frictions_x2: {"cagr": 0.1476769114448897, "ann_vol": 0.19413088813032636, "sharpe": 0.8073606938281521, "sharpe_excess": 0.7555098829523283, "max_drawdown": -0.3410921591330379, "total_return": 0.734916506268775, "turnover": 8.721262696187937, "n_trades": 480}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.1501883807246822, "ann_vol": 0.19411346077197406, "sharpe": 0.8186819084995467, "sharpe_excess": 0.7668270782420489, "max_drawdown": -0.34103821341682306, "total_return": 0.750152545761062, "turnover": 8.730284295666726, "n_trades": 480}
OOS: {"cagr": 0.04388328678743236, "ann_vol": 0.14122134422737073, "sharpe": 0.3747096870314201, "sharpe_excess": 0.10164213241414337, "max_drawdown": -0.17980680952849903, "total_return": 0.18641792338549457, "turnover": 7.088651169754683, "n_trades": 480}
FULL: {"cagr": 0.0958795393140992, "ann_vol": 0.1697958491841837, "sharpe": 0.624566902397879, "sharpe_excess": 0.4814577876937728, "max_drawdown": -0.34103821341682306, "total_return": 1.076412348949681, "turnover": 15.818935465421408, "n_trades": 960}
BENCHMARK: {"name": "mean_variance_max_sharpe", "is": {"cagr": 0.16300497005030823, "ann_vol": 0.234724356905625, "sharpe": 0.7611905980064242, "sharpe_excess": 0.7182578725703352, "max_drawdown": -0.33201592138903124, "total_return": 0.8294741722684202, "turnover": 27.783991777197627, "n_trades": 178}, "oos": {"cagr": 0.10433994265573054, "ann_vol": 0.19154976170048763, "sharpe": 0.6141416947999521, "sharpe_excess": 0.4127537398409585, "max_drawdown": -0.17334334962783915, "total_return": 0.484416959584121, "turnover": 24.917169301891285, "n_trades": 154}, "full": {"cagr": 0.13336584411456687, "ann_vol": 0.21423625464004817, "sharpe": 0.6919006612418975, "sharpe_excess": 0.5784761010750443, "max_drawdown": -0.33201592138903124, "total_return": 1.7157024884363539, "turnover": 52.70116107908892, "n_trades": 332}}
RUN_STATUS: 已回测
RESULTS_JSON: {"strategy": "839_ portfolio_optimization_a_comparative_stu", "data_range": {"start": "2018-01-02", "end": "2025-12-31", "is_end": "2021-12-31", "oos_start": "2022-01-03"}, "is": {"cagr": 0.1501883807246822, "ann_vol": 0.19411346077197406, "sharpe": 0.8186819084995467, "sharpe_excess": 0.7668270782420489, "max_drawdown": -0.34103821341682306, "total_return": 0.750152545761062, "turnover": 8.730284295666726, "n_trades": 480}, "oos": {"cagr": 0.04388328678743236, "ann_vol": 0.14122134422737073, "sharpe": 0.3747096870314201, "sharpe_excess": 0.10164213241414337, "max_drawdown": -0.17980680952849903, "total_return": 0.18641792338549457, "turnover": 7.088651169754683, "n_trades": 480}, "full": {"cagr": 0.0958795393140992, "ann_vol": 0.1697958491841837, "sharpe": 0.624566902397879, "sharpe_excess": 0.4814577876937728, "max_drawdown": -0.34103821341682306, "total_return": 1.076412348949681, "turnover": 15.818935465421408, "n_trades": 960}, "benchmark": {"name": "mean_variance_max_sharpe", "is": {"cagr": 0.16300497005030823, "ann_vol": 0.234724356905625, "sharpe": 0.7611905980064242, "sharpe_excess": 0.7182578725703352, "max_drawdown": -0.33201592138903124, "total_return": 0.8294741722684202, "turnover": 27.783991777197627, "n_trades": 178}, "oos": {"cagr": 0.10433994265573054, "ann_vol": 0.19154976170048763, "sharpe": 0.6141416947999521, "sharpe_excess": 0.4127537398409585, "max_drawdown": -0.17334334962783915, "total_return": 0.484416959584121, "turnover": 24.917169301891285, "n_trades": 154}, "full": {"cagr": 0.13336584411456687, "ann_vol": 0.21423625464004817, "sharpe": 0.6919006612418975, "sharpe_excess": 0.5784761010750443, "max_drawdown": -0.33201592138903124, "total_return": 1.7157024884363539, "turnover": 52.70116107908892, "n_trades": 332}}}
```

## 主要问题

1. **严重度 中｜行情版本和派发资金时点。** 快照只保留统一抓取时间，无法核对历史初次发布、迟报及更正。模型在除息日收盘将应收派发计入可用现金。若付款晚于下一次调仓，模型可提前动用这笔现金。这笔现金无法为除息日开盘的模拟成交出资。README 已披露这两个限制。见 `strategy.py:126–138`、`strategy.py:286–296`、`README.md:58`。
2. **严重度 中｜固定基金池的适用范围。** 池内基金可由样本前的公开名单确定，运行要求每只基金在全段都有有效报价。缺场次或报价无效会中止，代码无退市、清算和替代机制。固定产品家族的结果也可能受事后研究选择影响。见 `config.yaml:2`、`strategy.py:143–161`、`strategy.py:354–357`、`README.md:56`。
3. **严重度 中｜开盘成交与摩擦模型。** 同一开盘价同时作为数量计算和模拟成交的参考价，模型允许碎股并使用同轮卖出净款出资。固定滑点和佣金已入账，实际价差、冲击、流动性、拍卖排队、交割与税费未建模。见 `config.yaml:12–13`、`strategy.py:252–271`、`strategy.py:282–292`、`README.md:32–34`、`README.md:59`。
4. **严重度 中｜OOS 为回顾性切分。** 代码中的参数对照限于 IS，OOS 估计仍按当时历史滚动。现有材料缺少在后段行情出现前冻结研究设计与参数的记录。见 `strategy.py:234–245`、`strategy.py:374–396`、`README.md:43`、`README.md:57`。
5. **严重度 低｜运行元数据。** `backtest_results.md:5` 与 `backtest_results.md:7` 使用原目录的命令与日志路径，审查依据的编排器记录为审查副本路径。日志正文没有工作目录字段，哈希可证明内容一致，实际命令及路径依据编排器记录。`config.yaml:1` 的策略键在 `839_` 后含空格，日志忠实输出该键，与目录标识拼写有别。见 `strategy.py:404–405`、`codex_rerun_logs/rerun_20261128_041118.log:14`。上述差异不影响数字核对或结论。

## 数据与滞后

- 实际行情输入仅为免费公开的 Yahoo Finance 美元 ETF 日线及派发数据。代码在缓存缺失时才用 `yfinance.download` 读取配置中的十只 Select Sector SPDR 和 BIL，无付费 API、CRSP、WRDS、PERMNO、加密行情抓取、券商接口或订单发送代码。副本行情缓存的标的和使用字段与配置相符，缓存首行时间与官方日志相符。BIL 仅用于事后超额夏普计算。见 `config.yaml:2–3`、`strategy.py:104–161`、`strategy.py:308–319`、`strategy.py:381–398`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 价格采用 Yahoo 拆股口径的 `Open` 和 `Close`，不使用 `Adj Close`。日总收益由当日收盘、当日派发与前收盘构造。月末收盘后，用截至该日的历史总收益估计权重。默认隔一交易场次，在下一场次开盘模拟成交。输入中没有另需对齐发布日期的财报、宏观序列或指数成分数据。见 `config.yaml:9–11`、`strategy.py:118–121`、`strategy.py:149–161`、`strategy.py:230–248`、`strategy.py:286–299`、`strategy.py:381–385`。
- IS 为 2018-01-02 至 2021-12-31，OOS 为 2022-01-03 至 2025-12-31。主策略及基准跨界保有份额与现金。程序先按配置运行仅限 IS 的对照，再以原定参数分别模拟主策略和基准。分段只在计量时切片。见 `README.md:26`、`strategy.py:327–333`、`strategy.py:374–398`。
- 与论文的主要差异已在 README 披露。论文以印度 NSE 个股收盘价估计训练期权重，使用一年测试期，比较随机权重均值–方差、HRP 和自编码器。现实现保留 Ward 聚类、准对角排序与逆方差递归二分，改用美国行业 ETF、月度滚动日总收益和确定性长仓均值–方差基准，省去自编码器。论文不同章节引用的 NIFTY 选股截面日期也有出入。这些差异使两份结果的指标无法直接对比。见 `README.md:7–13`、`README.md:60`、`strategy.py:164–227`。[论文预印本，第 3–5 节](https://arxiv.org/pdf/2307.05048) [正式章节](https://www.intechopen.com/chapters/87767)

## 第二遍：滞后与幸存者偏差

- 从成交调用回溯，月末判定仅读交易日历月份边界。`fill_row = signal_row + lag`，且滞后必须至少一个交易场次。估计切片止于 `signal_row`，HRP 与基准均无未来收益标签、全样本标准化或成交日收盘输入。日历、报价或派发字段无效会报错，项目代码无前填、后填或缺价替代成交。见 `strategy.py:92–95`、`strategy.py:143–161`、`strategy.py:164–174`、`strategy.py:200–224`、`strategy.py:230–248`、`strategy.py:286–299`。
- 执行端不使用当天除息款来完成当天开盘调仓，也未发现其他须等待发布的信号外部数据。事后快照仍无法排除供应商迟报或修订，除息日与实际付款日之间仍有上述现金可用性偏差。统一的拆股份额口径在同一标的价格和派发同步缩放时不会改变相邻收益及成交金额。见 `strategy.py:118–121`、`strategy.py:132–139`、`strategy.py:252–271`、`strategy.py:286–299`、`strategy.py:383`、`README.md:42`、`README.md:58`。
- 2017 年公开招募说明书已列出整组基金。池内最新成立的 XLRE 在预热前已成立，样本开始后成立的 XLC 按固定起始批次规则未纳入。直接使用基金历史行情，无现今指数成分回填。池内报价覆盖所核缓存的整个日期范围，未发现明确按未来存续挑选个体基金的代码。固定基金家族的事后选择、全期完整报价约束，以及缺失退市或清算处理，仍限制对其他基金池的外推。见 `config.yaml:2–8`、`strategy.py:143–161`、`strategy.py:354–357`、`strategy.py:381–385`、`README.md:25`、`README.md:56`。[2017 年 SEC 招募说明书](https://www.sec.gov/Archives/edgar/data/1064641/000119312517021995/d281803d485bpos.htm) [基金发行方成立日期资料](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs)

## 成交数量检查

**PASS。** 主策略和基准共用 `simulate`。成交时传入的是成交场次的 `open_values[row]`、原有份额、此前现金与已滞后的权重（`strategy.py:274–292`、`strategy.py:395–396`）。原有份额乘开盘价得到现仓金额，开盘总资产乘目标权重再减现仓金额得到买卖差额。卖出净款与既有现金限制买入额，买卖金额按该开盘价折算为份额（`strategy.py:252–271`）。当日收盘只在开盘成交之后用于净值计算，`previous_value` 只用于计算日收益，当日派发同样在开盘成交之后才更新现金（`strategy.py:286–300`）。股数、交易名义金额和目标差额均无成交日收盘价或随后价格输入。开盘价同时用于定量和模拟成交，属本次判定允许的模型假设。

## 参数敏感性

- 主设定为固定基金池、多头月度再平衡、252 场次样本协方差和相关性、Ward 链接、1 场次滞后、每侧佣金和滑点各 5 bp。基准采用相同的估计窗口、成交时点及摩擦，优化时以零为参考利率。见 `config.yaml:2–17`、`strategy.py:164–174`、`strategy.py:200–221`、`strategy.py:230–245`、`strategy.py:374–396`。
- 官方日志的 `PARAM_COMBOS_TRIED: 6` 含主规格、一个固定基准和四个仅在 IS 运行的对照。默认 IS CAGR 约 15.02%，普通夏普 0.819，累计双边换手 8.73 倍。210 场次下分别约为 14.52%、0.795、8.80 倍，294 场次下约为 15.08%、0.819、5.93 倍。单链接下约为 14.52%、0.790、11.61 倍。佣金与滑点各加倍后约为 14.77%、0.807、8.72 倍。四组 IS 对照均为 480 笔模拟成交。见 `codex_rerun_logs/rerun_20261128_041118.log:3–9`、`strategy.py:336–350`、`strategy.py:389–396`、`strategy.py:415`。
- 现有 IS 对照里，收益和普通夏普变动相对小，窗口长度和链接方式明显影响换手。OOS 主规格 CAGR 约 4.39%，普通夏普 0.375，低于同段基准约 10.43% 和 0.614，也低于主规格 IS。该差异表明一次切分下的表现随区间变化，无法据此估计参数在 OOS 的敏感度。资产池、再平衡频率、滞后和参数组合交互均缺少对照。本节只使用官方日志及静态代码，未追加试跑或根据 OOS 调参。见 `codex_rerun_logs/rerun_20261128_041118.log:3–12`、`README.md:57`。

## 建议

1. 保留正式规格和当前结果供研究比较。补充运行元数据中的实际工作目录，并保存配置及行情快照的哈希，以便把后续日志与输入一并追溯。
2. 后续研究可分开记应收派发和可用资金，按实际到账日释放现金，记录数据首次可见时间及修订版本。保留样本前基金名单依据，并明确退市、清算及缺价规则。
3. 将来评估执行可复现性时，记录逐次模拟成交的信号日、开盘定量输入、买卖份额和费用。在预先确定的样本内范围复查开盘执行假设、滞后与摩擦后，再用预留时段评价固定规格。
