# REVIEW（Codex 自审）— 769_latent_variable_estimation_in_bayesian_b

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-27 19:50:20 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/769_latent_variable_estimation_in_bayesian_b_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:46:43 CET（Europe/Oslo），耗时 13 秒，退出码 0。本会话复用日志，未再次运行策略。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/769_latent_variable_estimation_in_bayesian_b_self/codex_rerun_logs/rerun_20261127_194706.log`。实测 SHA-256 为 `736358d3db64e5b643269041444a135a6f6454f6729cca28434eeea86288be14`，与 `backtest_results.md:8` 一致。结果文件记录的是原目录的命令与日志路径（`backtest_results.md:5–7`）。审查副本中的打包日志 `logs/run_20261127_194643.log`、编排器复跑日志和结果文件中的日志代码块字节一致。

## 数字核对

逐项核对 `backtest_results.md:9,15–32` 与官方日志。策略及 SPY 的 IS、OOS、FULL 指标逐字段与 `RESULTS_JSON` 一致，默认样本内敏感性行与 IS 行一致。模拟按有净成交的基金计笔，包含首次建仓（`strategy.py:269–285,296–307,333–334,420–427`）。IS 564 笔、OOS 585 笔，合计 1149 笔。

```text
ROBUSTNESS (IS only, fixed default): {"cagr": 0.06426288870438102, "ann_vol": 0.17902630138637476, "sharpe": 0.43750710069992366, "sharpe_excess": 0.4256709728400802, "max_drawdown": -0.4551551471036325, "total_return": 0.7511886286366911, "turnover": 6.830986139734167, "n_trades": 564}
ROBUSTNESS (training_sessions=210): {"cagr": 0.056836535038076175, "ann_vol": 0.1794422800369589, "sharpe": 0.39788018952587134, "sharpe_excess": 0.38632957185582306, "max_drawdown": -0.44323289958844314, "total_return": 0.6442774372527764, "turnover": 6.846595279333037, "n_trades": 558}
ROBUSTNESS (training_sessions=294): {"cagr": 0.05388400575980712, "ann_vol": 0.17779322240834053, "sharpe": 0.38417409404223984, "sharpe_excess": 0.3725691187558988, "max_drawdown": -0.4628970079422776, "total_return": 0.6034110560047976, "turnover": 6.949170782634577, "n_trades": 561}
ROBUSTNESS (friction_x2): {"cagr": 0.05845988184280948, "ann_vol": 0.17905289970881122, "sharpe": 0.4069291522176348, "sharpe_excess": 0.39528155000331056, "max_drawdown": -0.458450280668791, "total_return": 0.6671385827141973, "turnover": 6.829607297290763, "n_trades": 564}
LOOK_AHEAD_CHECK: Positive signal lag and matured labels. Bars and ex-date actions available by phase. Fill-day close and split-scale replay passed. IS prefix matched exactly.
IS: {"cagr": 0.06426288870438102, "ann_vol": 0.17902630138637476, "sharpe": 0.43750710069992366, "sharpe_excess": 0.4256709728400802, "max_drawdown": -0.4551551471036325, "total_return": 0.7511886286366911, "turnover": 6.830986139734167, "n_trades": 564}
BENCHMARK SPY IS: {"cagr": 0.07023873354193277, "ann_vol": 0.21320203261163087, "sharpe": 0.4248840923629261, "sharpe_excess": 0.4148789273775925, "max_drawdown": -0.5245443543751099, "total_return": 0.8416580489889973, "turnover": 0.11107126649793884, "n_trades": 1}
OOS: {"cagr": 0.10933668444609723, "ann_vol": 0.1763268146926987, "sharpe": 0.6772183939633781, "sharpe_excess": 0.5503278660380319, "max_drawdown": -0.3247534254820964, "total_return": 1.5380340015954501, "turnover": 7.901646822358985, "n_trades": 585}
BENCHMARK SPY OOS: {"cagr": 0.15063677353215033, "ann_vol": 0.18481310733496722, "sharpe": 0.8520820863900102, "sharpe_excess": 0.7309996879011901, "max_drawdown": -0.33722737548679615, "total_return": 2.523654642990137, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08654120975458479, "ann_vol": 0.17766826796156304, "sharpe": 0.5563505606888219, "sharpe_excess": 0.48729863802684387, "max_drawdown": -0.4551551471036325, "total_return": 3.4445762826872732, "turnover": 7.365725478240976, "n_trades": 1149}
BENCHMARK SPY FULL: {"cagr": 0.1096655225017944, "ann_vol": 0.1995178762579107, "sharpe": 0.6214687344565276, "sharpe_excess": 0.5596040264543248, "max_drawdown": -0.5245443543751099, "total_return": 5.489366935120202, "turnover": 0.05559694439188063, "n_trades": 1}
EXECUTION_CHECK: 216 monthly openings, minimum cash 5.81341615472e-13
RUN_STATUS: 已回测
PARAM_COMBOS_TRIED: 4
```

## 主要问题

1. **中｜样本外落后于 SPY。** 官方日志的 OOS 与 FULL 两段中，策略的复合年化收益、夏普和超额夏普均低于 SPY，最大回撤较浅。策略换手高，固定摩擦下的结果不能说明行业配置有超额收益，也无法识别贝叶斯后验单独带来的增益。`strategy.py:320–334,408–426`；`backtest_results.md:25–28`。
2. **中｜XLF 实物分派在持仓账中缺少独立处理。** 本次缓存把 2016-09-19 的 XLF 事件记为 `Stock Splits`，发行人向 XLF 持有人分派的是 XLRE 份额。代码沿用供应商的价格调整，并按 XLF 总收益指数维持头寸，没有单列应收或收到的 XLRE 份额、到账日期及处置。持有 XLF 跨过该事件时，敞口与现金账属于近似。日志未提供逐日持仓，无法从日志量化影响。`strategy.py:36–37,125–136,151–160,288–306`；`README.md:24–26`。[发行人致 SEC 的说明](https://www.sec.gov/Archives/edgar/data/1064641/000119312516698468/filename1.htm) · [发行人分派税务文件](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
3. **中｜固定基金池存在幸存者风险。** 固定现存名单并要求每个配置基金从纳入日起完整覆盖到期末。退市或长期缺报会中止整个回测，代码没有退出或清算路径。现有结果支持给定基金家族的事后回测，无法据此判定全历史基金池没有选择偏差。`config.yaml:2–19`；`strategy.py:81–89,125–136,293–300`；`README.md:24`。
4. **中｜开盘成交与摩擦是模拟假设。** 组合用当日开盘价同步定量并按同一价格成交，手续费与滑点按固定比例扣减。日线模型没有开盘竞价订单截止、跨基金开盘时差、流动性或规模冲击约束。按本次允许用成交日开盘定量的口径，这属于成交假设。`strategy.py:57–59,269–285,292–303`；`README.md:25,35`。[NYSE Arca 开盘竞价规则](https://www.nyse.com/trade/auctions)
5. **低｜缓存身份未包含基金纳入日期。** 缓存键使用代码列表和总起止日，写入的却是已按各基金纳入日期遮盖的数据。以后若提前某只基金的纳入日期，命中旧缓存可能因缺失提前区间而中止。本次固定配置与官方日志一致。`strategy.py:81–94,125–145`。
6. **低｜论文复现范围。** 高斯更新的增益形式与定理 3.2 的后验等价。其特征、岭回归和残差协方差估计、固定风险厌恶效用、样本与对照基准属于本地设定。`README.md:9–11` 已披露主要方法改动。官方结果只提供 SPY 对照，缺少论文中的等权及传统均值–方差对照。`strategy.py:169–219,229–238,408–426`。[论文第 3.4、4 节及附录 A](https://arxiv.org/html/2505.02185v1)

## 数据与滞后

- 唯一外部数据路径是 `yfinance` 的免费公开 Yahoo Finance 日线和公司行动，官方日志显示使用本地缓存，缓存时间戳与日志相符。缓存仅含 11 只行业 ETF、SPY 和 BIL 的开盘、收盘、股息、资本利得分配及拆分字段。代码中未发现 CRSP、WRDS、PERMNO、加密资产数据下载、付费接口、券商连接或下单代码。SPY 提供交易日历与买入持有基准，BIL 只进入超额夏普参照。`config.yaml:2–19`；`strategy.py:36–37,81–123,380–391,408–418`；`codex_rerun_logs/rerun_20261127_194706.log:1–3`。[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- 样本内为 2008-01-02 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。正式日收益序列连续，样本外承接既有持仓和现金，随时间用已到期结果滚动估计。参数变体只用截断至样本外起点之前的数据，完整模拟始终使用固定默认值。这个按日期切分的区间包含论文发表前的历史，代码与日志可核对本次运行中的选参隔离，无法确定策略设计历史中何时确定默认值。`README.md:23,31`；`config.yaml:16–19`；`strategy.py:338–345,388–418`。
- 月初首个交易日开盘调仓，收盘信号至少滞后一交易日。手续费 3 bps、滑点 5 bps，均按单边成交额计提，买卖成交额均计入。价格和公司行动是全部输入，无宏观或财务报表发布滞后。现金分派在除息日开盘计入总收益并假定立即再投资，现金支付时差、公告时点档案和供应商事后修订均未建模。`config.yaml:20–23`；`strategy.py:57–59,151–159,245–255,269–285`；`README.md:25–26,33`。

## 第二遍：滞后与幸存者偏差

- **滞后。** 重读从行情到成交的路径。开盘总收益指数使用前一日收盘指数、当日开盘和当日除息权益，收盘指数当日值在开盘计算中移后一档。上市前保留缺失，要求覆盖期间的报价缺失就报错，未见前填或后填报价。标签虽用负移位构造，但入模截片满足 `feature_stop - 1 + label_offset == signal_index`，最新特征和风险窗口也止于信号日。成交发生在下一交易日开盘。`strategy.py:110–136,151–160,229–265,292–306,338–355`。
- **发布时点。** 收盘数据和到期标签可在信号收盘后使用。开盘估值将分派金额视为除息日开盘已知，缓存只有提取时间和除息日字段，缺少逐事件公告时点，无法逐笔重建当时可见的金额。没有使用以后发布的宏观数据、财报或指数名单。`strategy.py:91–101,151–159,229–257`；`README.md:26,33`。
- **幸存者与实时纳入。** XLRE、XLC 的配置日期与发行人的 NYSE Arca 上市日及缓存首条开盘记录一致。上市以前遮盖全部字段，上市后仅在信号日已有完整特征、风险和到期标签窗口时纳入。按当时上市记录和可见历史可执行这项纳入规则。运行直接使用 ETF 行情，无须事后个股指数成分。跨全期固定的现存基金名单与完整覆盖门槛仍有事后筛选风险，完整覆盖是全局运行条件，没有进入逐月选权计算。`config.yaml:2–15`；`strategy.py:82–89,125–136,245–265,408–412`。[XLRE 官方上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC 官方上市资料](https://www.ssga.com/us/en/institutional/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**通过。** `execute_rebalance` 用旧分数单位乘以成交日开盘总收益指数得到旧持仓金额，加结转现金得开盘资金。求根时的目标金额、净成交额和摩擦均以这笔开盘资金与前一交易日确定的权重为输入。新分数单位等于目标金额除以同一个开盘指数，数量变化由新旧分数单位决定。`simulate` 先更新头寸和现金，随后才将当日收盘值用于组合估值。成交日收盘或后续价格不进入当笔资金、残余仓位、金额或数量。`strategy.py:151–160,245–265,269–285,288–307,311–316`。

官方扰动回放比较的是首个样本外调仓的开盘指数与目标权重，未直接比较成交数量。这一节的结论来自对定量函数及调用路径的单独静态追踪。`strategy.py:347–355`。

## 参数敏感性

- 默认项包括 100 日风险窗、252 条训练标签、21 日预测期、从 126 日前到 21 日前的动量、21／63 日均线和 63 日波动率。协方差收缩为 0.15、岭惩罚为 0.25、先验不确定性比例 `tau` 为 0.10，风险厌恶为 6.0，单基金上限 30%。执行参数为月频、滞后 1 个交易日、手续费 3 bps 和滑点 5 bps。`config.yaml:20–38`；`strategy.py:163–219,229–255`。
- 官方日志共四组。对照上面的 `ROBUSTNESS` 行，训练标签数改为 210 或 294 时，样本内 CAGR 和夏普均下降，波动率变化相对小，换手仍高。手续费与滑点同时翻倍也压低 CAGR 与夏普，反映对交易摩擦的敏感性。各变体仍有正 CAGR，且均记录了净成交，窗口变化已造成可见的绩效差异。`codex_rerun_logs/rerun_20261127_194706.log:4–7,17`；`strategy.py:388–409`。
- 风险窗、预测期及特征窗、收缩和岭惩罚、`tau`、风险厌恶及权重上限未做实证扰动。重叠标签使有效样本量下降，代码仅按期限折算误差，先验与观点共用价格样本，配置对相对估计收益和风险敏感。现有四组只能说明训练窗和固定摩擦附近的样本内表现。样本外只用于核对默认规格，本次未新增探测或选参。`strategy.py:169–219,239–257,388–410`。

## 建议

1. 保留正式结果中的全量日志，补充逐笔调仓的信号时间、定量价格、数量和名义金额，并将成交日收盘扰动测试扩展至成交数量与摩擦。
2. 如需检验历史基金池和成交假设，记录当时可见的基金上市、退市、公司行动公告及到账日期，补充实物分派的份额流水，并用开盘后可观察的成交基准评估摩擦。把等权行业组合与传统均值–方差组合加入同口径对照。
3. 今后的参数扰动应预先在样本内规定，覆盖先验比例、收缩、风险厌恶和集中度约束，并保持本次正式样本外结果和默认参数记录。
