# REVIEW（Codex 自审）— 933_fdr_controlled_portfolio_optimization_fo

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 13:35:23 CET（Europe/Oslo）
- 结论：待修
- 复跑：沿用编排器提供的已回测日志。任务所给命令为 `cd /workspace/codex_runs/quant_burn/review_runs/933_fdr_controlled_portfolio_optimization_fo_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 13:11:53 CET（Europe/Oslo），退出码 0，耗时 28 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/933_fdr_controlled_portfolio_optimization_fo_self/codex_rerun_logs/rerun_20261128_133145.log`，实算 SHA-256 为 `431b23c93dcf3ca0d172dbd6888a6b8792706c28c7d3f7dc63bdd0caa237eeb6`，与 `backtest_results.md:8` 一致。文档记载原策略目录下的命令及日志路径（`backtest_results.md:5–7`），警告也指向原策略路径（`codex_rerun_logs/rerun_20261128_133145.log:1`）。两份日志及文档内嵌日志逐字节一致。本审查沿用该次运行，本会话未执行回测。

## 数字核对

`backtest_results.md:15–32` 与复跑日志全文逐字节一致。IS、OOS、FULL 和 SPY 的指标行与 `RESULTS_JSON` 相同。样本内 244 笔与样本外 173 笔合计 417 笔，符合文档所列全样本笔数。每笔指一次超过数值阈值的标的金额变动（`strategy.py:315–321`、`strategy.py:380–381`），有实际模拟买卖。以下为日志原文。

```text
ROBUSTNESS (IS ONLY)
target_fdr=0.25 {"cagr": 0.11396296560505137, "ann_vol": 0.15382441122215074, "sharpe": 0.7788283850056512, "sharpe_excess": 0.7484579932976754, "max_drawdown": -0.19722014035869007, "total_return": 1.6368947404515688, "turnover": 6.953930070839622, "n_trades": 218, "tracking_error_ann": 0.0935257212216612, "active_return_ann": -0.014297588681504521, "mean_stock_count": 3.4752650176678443, "empty_signals": 3, "missing_open_rebalances": 0}
target_fdr=0.35 {"cagr": 0.1248250290952937, "ann_vol": 0.14864082942823778, "sharpe": 0.8659914429742838, "sharpe_excess": 0.8346866761519116, "max_drawdown": -0.19964180086919392, "total_return": 1.8770928053437097, "turnover": 6.854535267871416, "n_trades": 255, "tracking_error_ann": 0.08553316928800848, "active_return_ann": -0.005378720086643352, "mean_stock_count": 4.026060070671378, "empty_signals": 2, "missing_open_rebalances": 0}
cost_and_slippage_multiplier=2 {"cagr": 0.1233292387568048, "ann_vol": 0.14959462499529655, "sharpe": 0.852498732053102, "sharpe_excess": 0.8213089851982834, "max_drawdown": -0.20124108114002215, "total_return": 1.8429018675955757, "turnover": 6.676216140308839, "n_trades": 244, "tracking_error_ann": 0.08544585261965237, "active_return_ann": -0.006571178317647776, "mean_stock_count": 3.9730565371024733, "empty_signals": 3, "missing_open_rebalances": 0}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.1308682985929288, "ann_vol": 0.1495144459149903, "sharpe": 0.8976312107648129, "sharpe_excess": 0.8664127521095033, "max_drawdown": -0.19964196098390552, "total_return": 2.0189815418648878, "turnover": 6.682328197861874, "n_trades": 244}
IS TRACKING: {"tracking_error_ann": 0.08518884525662751, "active_return_ann": 0.00010842666540549249, "mean_stock_count": 3.9730565371024733, "empty_signals": 3, "missing_open_rebalances": 0}
OOS: {"cagr": 0.10369270792846375, "ann_vol": 0.2412685927557819, "sharpe": 0.5305643120966181, "sharpe_excess": 0.4220160705623749, "max_drawdown": -0.3856237517864667, "total_return": 0.8047161692524882, "turnover": 7.573310773443866, "n_trades": 173}
OOS TRACKING: {"tracking_error_ann": 0.14059713982015135, "active_return_ann": -0.0336660629236362, "mean_stock_count": 3.792440318302387, "empty_signals": 0, "missing_open_rebalances": 0}
FULL: {"cagr": 0.11992445363584947, "ann_vol": 0.19151436545660752, "sharpe": 0.6878336074388396, "sharpe_excess": 0.6184937554819739, "max_drawdown": -0.3856237517864669, "total_return": 4.448404803278383, "turnover": 7.038532260422225, "n_trades": 417}
FULL TRACKING: {"tracking_error_ann": 0.11070602237422936, "active_return_ann": -0.013394205969874166, "mean_stock_count": 3.90084835630965, "empty_signals": 3, "missing_open_rebalances": 0}
BENCHMARK SPY: {"cagr": 0.13919532847000338, "ann_vol": 0.1716416407026556, "sharpe": 0.8455070823382514, "sharpe_excess": 0.7681153591692316, "max_drawdown": -0.3372273754869104, "total_return": 6.033575643361464, "turnover": 0.06680805938494168, "n_trades": 1}
```

## 主要问题

1. **严重度 高｜固定股票池存在可定位的历史证券身份问题。** `config.yaml:2–74` 固定了 72 个股票代码，未给出名单形成时间、当期成分资格或历史证券映射。`LIN` 已进入首次调仓的训练候选，详细证据见第二遍审查。此问题影响样本内外结果的历史解释，是本次判定待修的依据。现有日志没有标的级成交明细，无法据此判断上市前是否发生过该代码的模拟成交或量化影响。
2. **严重度 中｜分配款在除息日开盘即投入。** `strategy.py:141–155`、`strategy.py:336–350` 将已持仓标的的分配额计入开盘市值，再用该市值计算调仓预算。代码缺少实际派付日、应收款和再投资成交成本，可能提前使用尚未到账的资金。若持仓后来停牌或退市，陈旧估值可以延续，且缺失相关开盘报价会跳过整次调仓（`strategy.py:150–154`、`strategy.py:341–350`），代码未定义退市处理。
3. **严重度 中｜论文方法为近似实现。** 代码采用高斯虚拟变量、相关邻域惩罚及多头满仓岭回归，保留论文的核心结构（`strategy.py:158–229`、`strategy.py:232–254`）。论文采用 S&P 500 指数、不同样本和更细相关阈值网格，本实现使用 SPY、固定股票子集和有限次模拟。论文定理 1 要求虚拟实验次数趋于无穷，本回测的估计 FDP 阈值不能证明实际 FDR 达标。原目录和审查副本均缺少策略 `README.md`，无法核对其中的声明。 [论文第 III–IV 节](https://arxiv.org/html/2401.15139v2)
4. **严重度 低｜运行记录与指标口径应补充说明。** `backtest_results.md:15–16` 记录了 `float_precision` 弃用警告，代码位置为 `strategy.py:115`。副本的 `NOT_EVIDENCE.txt:2` 另有批次终止标记，未列出可归到本日志的命令或哈希，本审查以任务指定且哈希一致的日志为准。换手率为年化双边成交额比例，SPY 对照的初始买入未扣交易摩擦（`strategy.py:315–321`、`strategy.py:380`、`strategy.py:455–469`）。

## 数据与滞后

- 输入仅为免费公开的 Yahoo Finance 日线及分配数据，使用 `yfinance.download` 或读取对应本地快照。股票用于持仓，SPY 用于跟踪及对照，BIL 用于超额夏普计算。运行路径未调用付费数据、CRSP、WRDS、PERMNO、加密资产数据、券商接口或下单代码（`strategy.py:60–117`、`strategy.py:361–381`、`strategy.py:419–423`、`config.yaml:2–76`）。 [yfinance 项目说明](https://github.com/ranaroussi/yfinance)
- 常规调仓在季度首个交易日开盘，信号使用前一交易日收盘及更早信息（`config.yaml:91–95`、`strategy.py:267–298`）。成本与滑点各 5 bp，按买入和卖出金额分别扣，合计按双边成交额收取 10 bp。滑点作为固定比例费用。模拟以各标的开盘价完成调仓，未模拟订单排队、成交量限制或整股取整。空信号维持原持仓，现金不计息（`strategy.py:302–355`、`strategy.py:402`）。
- 回测区间为 2011-01-03 至 2025-12-31，以 2020-01-01 为样本外切点。扰动测试只运行于切点以前，正式样本外段承接样本内持仓并按固定配置滚动拟合。代码要求单独计算的样本内结果与连续运行前缀精确一致。材料未记录默认参数和股票池最初确定的时间（`config.yaml:77–98`、`strategy.py:425–453`、复跑日志第 18 行）。

## 第二遍：滞后与幸存者偏差

- 沿执行路径重读，股票收益和同期 SPY 收益均止于信号日收盘。候选过滤、标准化、筛选和权重拟合同用这一段历史，未读取成交日或之后的标签（`strategy.py:146–149`、`strategy.py:272–298`）。成交检查使用实际开盘报价，陈旧估值采用只向前延用的 `ffill` 并滞后一日用于开盘估值。未发现用后来报价补早期训练样本，或用陈旧价成交（`strategy.py:150–155`、`strategy.py:328–350`）。
- 模型未读入宏观发布、财报或成分公告。分配金额按历史除息日使用，股票事件公告时间、到账时间和数据修订时间均未纳入执行判断。拆股调整后的 OHLC 用于同股价格比值，分配额用同一拆股基准（`strategy.py:68–74`、`strategy.py:108–117`、`strategy.py:141–154`）。
- 历史股票池没有逐期成分记录，也没有按当时已知信息生成代码及证券身份的规则。只读检查缓存发现，`LIN` 在 2010-01-04 已有开收盘报价，首次调仓前的完整收益窗口也满足过滤条件（`data_cache/yahoo_daily_594d67751b9460e5.csv:5`、`data_cache/yahoo_daily_594d67751b9460e5.csv:256–257`、`config.yaml:42`、`strategy.py:279–293`）。发行人公告的 Linde plc 同代码纽约首日为 2018-10-31，前身 Praxair 已退市。实现未区分两者，因而将后来证券名下的历史直接纳入早期筛选。滚动缺值过滤无法消除这项偏差。SPY 和 BIL 均早于取数起点成立，快照中两者覆盖至样本末日，代码要求代理价格完整（`config.yaml:75–81`、`strategy.py:128–139`、`data_cache/yahoo_daily_594d67751b9460e5.csv:5`、`data_cache/yahoo_daily_594d67751b9460e5.csv:4028`）。 [Linde 上市公告](https://www.linde.com/news-and-media/2018/business-combination-between-praxair-and-linde-ag-successfully-completed) · [SPY 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日开盘存量市值由前日持仓乘以隔夜因子形成，因子仅用前一估值、成交日开盘价和当日分配额（`strategy.py:150–154`、`strategy.py:336–338`）。`opening_rebalance` 根据开盘存量市值、现金、已滞后的目标权重及成本求解新持仓金额、买卖金额和剩余现金。代码以金额记账，隐含股数按成交日开盘报价换算。成交日收盘只在此后乘入日内收益作估值，成交金额及剩余现金均不使用成交日收盘或更晚价格（`strategy.py:302–321`、`strategy.py:341–354`）。

## 参数敏感性

- 主要参数为 60 个交易日回看、目标 FDR 0.30、32 次虚拟实验、虚拟变量数为候选数的 2 倍、最多 10 个停止点、21 个相关阈值网格点、岭惩罚 0.000001、随机种子 933，以及季度频率、一交易日滞后和两项 5 bp 摩擦（`config.yaml:82–98`）。阈值、虚拟实验次数、随机种子及邻域网格会改变离散的入选结果。窗口和季度频率控制更新速度，岭惩罚改变入选后的权重（`strategy.py:158–229`、`strategy.py:232–298`）。
- 官方样本内记录共四种组合。目标 FDR 从 0.30 改为 0.25 或 0.35 时，成交数从 244 变为 218 或 255，年化跟踪误差约为 8.52%、9.35%、8.55%，年化主动收益由接近零变为约 −1.43% 或 −0.54%。误差对更严格阈值敏感，入选组合及主动收益对两侧扰动均有反应。成本和滑点翻倍时仍为 244 笔，CAGR 从约 13.09% 降至 12.33%（复跑日志第 5–11 行）。
- 基准配置的样本外跟踪误差约 14.06%，年化主动收益约 −3.37%（复跑日志第 13 行），显示该配置在样本外跟踪偏离扩大。官方扰动未覆盖种子、窗口、股票池或调仓频率，稳健性证据限于样本内所列两种扰动。本审查沿用官方输出判断敏感性，未运行参数探针或另行选参。

## 建议

先提供可按历史日期执行的候选池规则和证券代码映射，修正 `LIN` 上市前数据的归属，并定义停牌和退市时的估值与退出规则。随后补充说明除息日再投资及其资金假设、双边成本、SPY 对照口径、论文实现差异和参数确定时间。用当期可得的证券池检视结果时，继续按既定切点约束选参。
