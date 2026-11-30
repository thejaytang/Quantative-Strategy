# REVIEW（Codex 自审）— 840_generative_meta_learning_robust_quality

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写此策略副本。
- 审查时间：2026-11-28 04:15:22 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑。本会话未执行策略或启动新的敏感性探测。
  - 命令：`cd /workspace/codex_runs/quant_burn/review_runs/840_generative_meta_learning_robust_quality_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
  - 开始于 2026-11-28 04:10:59 CET（Europe/Oslo），耗时 23 秒，退出码 0。
  - 日志：`/workspace/codex_runs/quant_burn/review_runs/840_generative_meta_learning_robust_quality_self/codex_rerun_logs/rerun_20261128_041204.log`
  - 重新计算的 SHA-256 为 `8e7f62b01e16e7b7e26bac34f1300f6757e4f6e14381dbb54236b39587ee0992`，与 `backtest_results.md:8` 一致。复跑日志与副本内 `logs/run_20261128_041059.log` 及结果文档内嵌日志逐字一致。结果文档第 5、7 行记载的是原目录路径，复跑工作目录与日志位置采用编排器提供的副本路径。

## 数字核对

`backtest_results.md:15–33` 与官方日志全部 19 行逐字一致。摘要的全样本交易数 766 与日志一致，等于样本内 494 加样本外 272。代码按开盘调仓中各 ETF 的有效净成交分别计数，并要求两段均有成交（`strategy.py:224–230`、`strategy.py:263`、`strategy.py:341–342`）。样本外策略的年化波动和最大回撤幅度低于同池等权基准，年化收益、夏普和超额夏普也低于基准，年化双边换手更高。

```text
STRATEGY_IS: {"cagr": 0.08851939367016803, "ann_vol": 0.0770077992434392, "sharpe": 1.1401154817894208, "sharpe_excess": 1.0869543527086012, "max_drawdown": -0.1298848733331105, "total_return": 1.538710508780234, "turnover": 1.9548362766921457, "n_trades": 494}
BENCHMARK_IS (monthly equal weight): {"cagr": 0.12224067891437396, "ann_vol": 0.10341191376331285, "sharpe": 1.1671741004308058, "sharpe_excess": 1.1262809508134939, "max_drawdown": -0.16693727743501363, "total_return": 2.5493682514497364, "turnover": 0.43096237981054825, "n_trades": 660}
STRATEGY_OOS: {"cagr": 0.08171025581432789, "ann_vol": 0.1135355606556433, "sharpe": 0.7486790629533518, "sharpe_excess": 0.5184822768571581, "max_drawdown": -0.24396583936227267, "total_return": 0.6000156858844454, "turnover": 1.6845327327406638, "n_trades": 272}
BENCHMARK_OOS (monthly equal weight): {"cagr": 0.12031538499738481, "ann_vol": 0.14684135706267498, "sharpe": 0.847351576799733, "sharpe_excess": 0.6691563483492522, "max_drawdown": -0.26058190542887516, "total_return": 0.9735976575769303, "turnover": 0.32934856711368127, "n_trades": 360}
STRATEGY_FULL: {"cagr": 0.08611316325036467, "ann_vol": 0.09155526170213346, "sharpe": 0.9481890783063323, "sharpe_excess": 0.8188185804880124, "max_drawdown": -0.24396583936227145, "total_return": 3.0619766359680876, "turnover": 1.8595093954295554, "n_trades": 766}
BENCHMARK_FULL (monthly equal weight): {"cagr": 0.1215613157464539, "ann_vol": 0.12051054245607803, "sharpe": 1.0124751899732596, "sharpe_excess": 0.9135056017434697, "max_drawdown": -0.2605819054288748, "total_return": 6.005024866939088, "turnover": 0.3951266385694642, "n_trades": 1020}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "840_generative_meta_learning_robust_quality", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08851939367016803, "ann_vol": 0.0770077992434392, "sharpe": 1.1401154817894208, "sharpe_excess": 1.0869543527086012, "max_drawdown": -0.1298848733331105, "total_return": 1.538710508780234, "turnover": 1.9548362766921457, "n_trades": 494}, "oos": {"cagr": 0.08171025581432789, "ann_vol": 0.1135355606556433, "sharpe": 0.7486790629533518, "sharpe_excess": 0.5184822768571581, "max_drawdown": -0.24396583936227267, "total_return": 0.6000156858844454, "turnover": 1.6845327327406638, "n_trades": 272}, "full": {"cagr": 0.08611316325036467, "ann_vol": 0.09155526170213346, "sharpe": 0.9481890783063323, "sharpe_excess": 0.8188185804880124, "max_drawdown": -0.24396583936227145, "total_return": 3.0619766359680876, "turnover": 1.8595093954295554, "n_trades": 766}, "benchmark": {"cagr": 0.1215613157464539, "ann_vol": 0.12051054245607803, "sharpe": 1.0124751899732596, "sharpe_excess": 0.9135056017434697, "max_drawdown": -0.2605819054288748, "total_return": 6.005024866939088, "turnover": 0.3951266385694642, "n_trades": 1020}}
```

## 主要问题

1. **中｜固定资产池存在事后选择与幸存者偏差。** 五只基金均存续到样本末期，等权基准也沿用这组基金。结果可描述这组资产的历史表现，对按历史时点构建的基金池缺少证据。README 已披露这项局限（`config.yaml:2–3`、`strategy.py:271`、`strategy.py:334–335`、`README.md:40`）。
2. **中｜执行模型提前使用分派资金。** 除息日开盘即把分派合成再投入原 ETF，并将其计入可用于调仓的资产价值。现金到账、开盘成交量和冲击均未建模，同一开盘卖出所得也可立即抵扣买入。TLT 缓存在 2020-02-03 的月初调仓日有分派记录，分派时点假设会进入相应持仓的开盘估值。README 已明确披露这些假设（`strategy.py:120–132`、`strategy.py:211–230`、`strategy.py:237–244`、`data_cache/TLT_20070601_20251231_raw_daily.csv:3193`、`README.md:26–27`、`README.md:43`）。
3. **中｜样本外证据限于单一事后切分。** 程序中的参数扰动仅在样本内执行，默认完整路径复用配置并通过样本内前缀逐项精确比较。代码与日志无法追溯设计阶段何时选定资产池、切分和默认值（`config.yaml:2–20`、`strategy.py:307–339`、`README.md:33–35`、`README.md:41`）。
4. **低｜退化窗口缺少数值保护。** 片段零波动会使对数波动率或相关性成为非有限值，等权组合零方差会使质量评分的分母为零。K-means 可能因此报错，候选评分也未在取 `argmin` 前检查有限性。本次官方运行正常完成（`strategy.py:136–151`、`strategy.py:155–169`、`strategy.py:184–192`）。
5. **低｜参考实现的描述可更精确。** 本地 README 的滚动聚类、收缩协方差最小方差和集成描述与代码一致，并明确披露对论文模型和目标的替换。上游入口的相关性罚项作用于经随机置零处理的跟踪偏差，SparseMax 和按末段误差保存权重出现在生成器脚本中。本地路径直接使用候选收益相关性，未调用参考实现（`README.md:9–20`、`README.md:45`、`strategy.py:28–34`、`strategy.py:136–192`）。[论文方法与实验](https://arxiv.org/html/2307.07811#S3) · [上游入口](https://raw.githubusercontent.com/kayuksel/generative-opt/main/main.py) · [上游生成器](https://raw.githubusercontent.com/kayuksel/generative-opt/main/gnn_es_index.py)

## 数据与滞后

- **数据。** 当前配置只读取 Yahoo Finance 免费公开的 SPY、QQQ、IWM、TLT、GLD 和 BIL 日线及分派。缓存缺失时，网络请求限于匿名访问 Yahoo Finance 的 chart 端点；加载时记录 CSV 中的抓取时间。BIL 的收益只进入事后超额夏普计算。执行路径未接入 CRSP、WRDS、PERMNO、加密货币数据、付费 API、券商或下单代码（`config.yaml:2–3`、`strategy.py:40–101`、`strategy.py:248–259`、`strategy.py:271`、`strategy.py:295–310`）。[Yahoo Finance 公开历史行情示例](https://finance.yahoo.com/quote/SPY/history/)
- **样本与费率。** 预热自 2007-06-01，计绩自 2009-01-02，样本内截至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，承接前段持仓与现金。上月末收盘形成信号，默认于下一交易日开盘调仓。买卖各按成交名义金额扣 3 bps 费用和 5 bps 滑点，经同一 8 bps 摩擦率扣减；等权基准复用成交日与摩擦率（`config.yaml:5–9`、`config.yaml:22–26`、`strategy.py:195–207`、`strategy.py:211–230`、`strategy.py:273–283`、`strategy.py:330–340`、`README.md:25–27`）。
- **可用时点。** 输入为开收盘价和公司行动，无财报、宏观发布值或事后指数权重。股息和资本利得按除息日进入隔夜收益，历史快照只附抓取时刻，缺少公告时刻及历史版本，无法核实每笔金额在相应开盘前已知或排除供应商事后修订（`strategy.py:75–101`、`strategy.py:120–132`、`README.md:42–43`）。

## 第二遍：滞后与幸存者偏差

- **前视。** 本遍只重读信号、成交和计价路径。以月初首个交易日为 `row`，目标窗口 `[row-lookback:row]` 止于上一交易日收盘，成交行是 `row+lag-1`，且 `lag >= 1`。标准化、K-means 标签与候选评分都在该历史窗口内重估，未见未来收益标签。开盘调仓完成后才计入当日收盘。单只基金缺行造成日历不一致，或已有行的开收盘价无效时，程序会报错。未见向前或向后填充行情。若所有输入同时缺失同一交易日，日历交叉比较无法识别。成交前仅按当天开盘和生效日分派更新持仓；分派的公告滞后无法用该快照核对（`strategy.py:112–132`、`strategy.py:155–207`、`strategy.py:233–244`、`strategy.py:282–283`、`strategy.py:307–310`）。
- **幸存者。** 六份本地快照自预热首日已有报价至结束日，未见样本期内新上市之前的价格回填。QQQ 早段价格归于同一基金，彼时纳斯达克代码为 QQQQ，2011-03-23 改为 QQQ；以今日代码读取连续基金历史，缺少逐日证券主表。固定清单与期末报价硬要求也使基金清盘、退市或缺乏尾段数据时整段报错，没有按当时已知名单动态准入、退出或结算的规则。配置和代码均未使用事后指数成分名单（`config.yaml:2–9`、`strategy.py:72–81`、`strategy.py:105–127`、`strategy.py:271`、`README.md:40`）。[QQQ 基金公告](https://www.sec.gov/Archives/edgar/data/1067839/000110465912078569/a12-27371_2497.htm) · [BIL 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 调仓前各 ETF 名义价值为上日收盘持仓价值乘以 `(当日开盘价 + 当日分派) / 上日收盘价`。二分法用该开盘组合价值、现金、滞后的目标权重和摩擦率，解出目标持仓名义金额。净成交是目标金额与原持仓开盘金额之差，等效份额以当日开盘价折算，剩余现金也按同一开盘金额和摩擦结算。成交日收盘只在成交规模确定后用于日终计价，成交金额、等效份额和剩余现金均不依赖当日收盘或之后的行情（`strategy.py:120–132`、`strategy.py:195–207`、`strategy.py:211–230`、`strategy.py:237–244`）。

## 参数敏感性

- 默认参数为 252 日窗口、21 日片段、3 个市场状态、3 个资产组、3 个子组合、0.15 协方差收缩、0.65 单资产权重上限、0.30 多样性罚项及聚类种子 462。执行参数为月频、滞后 1 个交易日、3 bps 费用和 5 bps 滑点（`config.yaml:11–30`）。
- 官方日志的六组策略设置包括默认值和五个样本内单项扰动。默认样本内年化收益约 8.85%。窗口改为 210、294 日分别约 8.74%、8.53%，年化双边换手约 220.15%、174.62%，默认约 195.48%。罚项改为 0.15、0.45，年化收益分别约 8.87%、8.67%。双倍摩擦下约 8.68%。这组扰动下，换手对窗口长度的反应比年化收益更明显（`codex_rerun_logs/rerun_20261128_041204.log:3–9`、`codex_rerun_logs/rerun_20261128_041204.log:17`）。
- 片段长度、聚类数与种子、收缩与权重上限、集成规模、资产池及成交时点没有对应的扰动结果。少数片段可主导单个状态的协方差估计，聚类与离散候选选择也可能在窗口滚动时改变配置。这份日志支持有限的样本内稳健性判断；样本外只运行默认配置，未用其结果选参（`strategy.py:155–192`、`strategy.py:311–340`）。

## 建议

- 保留默认配置及官方日志作为这组固定资产的研究基线。后续若评估选池规则，先冻结资产准入、上市、代码变更和清盘处理规则，再用当时可见的数据和事先锁定的检验区间比较等权基准。
- 对分派按公告时间和到账日单独建账，检查开盘可用资金与成交假设；用独立的交易所日历核对报价日期，并在选择候选组合前检查评分的有限性。归档时让结果文档明确区分报告所引日志路径与编排器的实际运行路径。
