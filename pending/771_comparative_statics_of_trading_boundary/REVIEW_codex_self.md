# REVIEW（Codex 自审）— 771_comparative_statics_of_trading_boundary
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:53:15 CET（Europe/Oslo）
- 结论：待修
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/771_comparative_statics_of_trading_boundary_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 19:47:17 CET 启动，退出码 0，耗时 79 秒，状态为已回测。本会话复用这一次官方复跑日志。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/771_comparative_statics_of_trading_boundary_self/codex_rerun_logs/rerun_20261127_194849.log`。实算 SHA-256 为 `fe902a6d1c60a56370a8c0255ef88253586a1ae4c3256af9e2f522b514f5c8a4`，与 `backtest_results.md:8` 一致，全部结果行也逐字一致。`backtest_results.md:5–7` 写的是原目录命令和日志路径，上述命令采用编排器提供的副本路径。退出码和耗时来自编排器和报告元数据。

## 数字核对

`backtest_results.md:15–29` 与官方日志正文逐字一致。结构化核对也一致，包括样本内参数变体、分期指标、全期和基准指标。全期 103 笔模拟成交为样本内 68 笔加样本外 35 笔。成交计数来自非零开盘成交额，成交同时改变现金和份额（`strategy.py:235–254, 278–279, 325–326`）。全期策略的年化收益率和两项夏普均低于 SPY 买入持有基准，最大回撤在所示精度下近乎相同。

```text
DATA_FETCHED_AT: 2026-11-27T18:43:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized quotes; ex-date open reinvestment of distributions
ROBUSTNESS (IS only)
default: {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}
shorter_lookback: {"cagr": 0.0895559547036977, "ann_vol": 0.13138139271589452, "sharpe": 0.7188230392208467, "sharpe_excess": 0.700062301880367, "max_drawdown": -0.19762466113402122, "total_return": 1.3545294299546273, "turnover": 1.0711514609238006, "n_trades": 44}
longer_lookback: {"cagr": 0.09396507486594663, "ann_vol": 0.13929314603075652, "sharpe": 0.7146513719725773, "sharpe_excess": 0.6968068941292906, "max_drawdown": -0.19351847234803543, "total_return": 1.4514072714934323, "turnover": 0.47600495219889705, "n_trades": 30}
double_friction: {"cagr": 0.092967412340341, "ann_vol": 0.13767759423176798, "sharpe": 0.7147851026431835, "sharpe_excess": 0.6967435733402487, "max_drawdown": -0.193518472348035, "total_return": 1.4291778939560817, "turnover": 0.6106554495053667, "n_trades": 71}
finer_grid: {"cagr": 0.09346476059278541, "ann_vol": 0.13764434987518986, "sharpe": 0.7182303820482431, "sharpe_excess": 0.7001812772053515, "max_drawdown": -0.19351847234803576, "total_return": 1.4402367626717725, "turnover": 0.6203411495349536, "n_trades": 71}
LOOK_AHEAD_CHECK: prior-session signals; FRED observation cutoff; split-free SPY, split-normalized BIL and ex-date distributions; exact independent IS prefix
PARAM_COMBOS_TRIED: 5
IS 2009-01-02 to 2018-12-31: {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}
OOS 2019-01-02 to 2025-12-31: {"cagr": 0.10952350745523365, "ann_vol": 0.17019800171561902, "sharpe": 0.696243216017486, "sharpe_excess": 0.5475878616355182, "max_drawdown": -0.33722737548690984, "total_return": 1.0665175784399121, "turnover": 1.0268361257310543, "n_trades": 35}
FULL 2009-01-02 to 2025-12-31: {"cagr": 0.10006026102474386, "ann_vol": 0.15189018290472456, "sharpe": 0.7041873651786901, "sharpe_excess": 0.6260634299218851, "max_drawdown": -0.33722737548690984, "total_return": 4.0438863131881275, "turnover": 0.7864850816049769, "n_trades": 103}
BENCHMARK (SPY buy and hold): {"cagr": 0.14714155092732262, "ann_vol": 0.17899258112349903, "sharpe": 0.8568006010891699, "sharpe_excess": 0.7902701646442398, "max_drawdown": -0.33722737548690995, "total_return": 9.270618061007088, "turnover": 0.058886473608765005, "n_trades": 1}
RESULTS_JSON: {"strategy": "771_comparative_statics_of_trading_boundary", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}, "oos": {"cagr": 0.10952350745523365, "ann_vol": 0.17019800171561902, "sharpe": 0.696243216017486, "sharpe_excess": 0.5475878616355182, "max_drawdown": -0.33722737548690984, "total_return": 1.0665175784399121, "turnover": 1.0268361257310543, "n_trades": 35}, "full": {"cagr": 0.10006026102474386, "ann_vol": 0.15189018290472456, "sharpe": 0.7041873651786901, "sharpe_excess": 0.6260634299218851, "max_drawdown": -0.33722737548690984, "total_return": 4.0438863131881275, "turnover": 0.7864850816049769, "n_trades": 103}, "benchmark": {"cagr": 0.14714155092732262, "ann_vol": 0.17899258112349903, "sharpe": 0.8568006010891699, "sharpe_excess": 0.7902701646442398, "max_drawdown": -0.33722737548690995, "total_return": 9.270618061007088, "turnover": 0.058886473608765005, "n_trades": 1}}
```

## 主要问题

1. **严重度 高｜补录的 FRED 利率被提前使用。** `strategy.py:60–65, 90–96, 108–117, 225–227, 250`；`config.yaml:12`。按缓存和代码复核，2020-08-24 的计息使用 2020-08-21 行的利率，后者按两自然日截止规则选中 2020-08-19 的 DGS3MO 观测。ALFRED 的 2020-08-24 历史版本中该观测为空，2020-08-25 版本才显示数值。美联储 H.15 公告也记录了这一天的缺漏与补录。以策略指定的 FRED 数据源为准，回测在补录可得前已将该利率送入隔夜和日内现金计算。这条路径在持有现金时可改变开盘组合价值和成交数量。本审查未计算该事件对成交笔数或绩效的影响。 [ALFRED 8 月 24 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS3MO&cosd=2020-08-18&coed=2020-08-21&vintage_date=2020-08-24) · [ALFRED 8 月 25 日版本](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS3MO&cosd=2020-08-18&coed=2020-08-21&vintage_date=2020-08-25) · [美联储 H.15 补录公告](https://www.federalreserve.gov/feeds/h15.html)
2. **严重度 中｜开盘撮合与分派处理会影响执行成本。** `strategy.py:225–250`；`README.md:32–34, 47`。默认双向每笔成交按开盘名义金额扣佣金 5 基点、滑点 3 基点，现金按合计 8 基点扣减，边界求解也计入同一摩擦（`config.yaml:18–19`；`strategy.py:44–46, 155–170, 238–246`）。代码得知开盘价后用该价格定量并成交，允许零碎份额，并把除息日分派在开盘即按比例再投资于隔夜份额。README 已披露这些近似。真实撮合、付款时点、结算和容量会影响当时可用仓位与实际成本。
3. **严重度 中｜固定标的有事后选择偏差。** `config.yaml:2–5`；`strategy.py:283–285`；`README.md:47`。SPY 和 BIL 均为事后指定的持续存续 ETF。结果适用于这两个固定标的组成的历史研究设定，缺少对其他标的或含退市基金的历史基金池的覆盖。
4. **严重度 低｜README 的收盘价扰动检查缺少本次运行证据。** `README.md:40`；`strategy.py:310–321, 329–337`。正式入口的断言比较独立样本内路径与全期的样本内前缀，官方日志也只列出这个检查。本副本未附 README 所述的收盘价扰动测试或相应日志。本次用静态数据流单独检查成交数量。
5. **严重度 低｜行情完整性检查可能放过共同缺失的交易日。** `strategy.py:69–79, 101–106, 188–190`。两 ETF 日期一致和端点覆盖检查允许两条行情同时缺少同一交易日。若出现共同缺口，滚动窗口和按行计算的交易日滞后会沿剩余行计算。此次未据此判定缓存存在缺口。

## 数据与滞后

- 数据入口限于免费公开可访问的 Yahoo Finance SPY、BIL 日线与分派，以及 FRED DGS3MO CSV。缓存存在时从本地读取（`strategy.py:49–66, 83–102, 283–285`；`config.yaml:2–5`）。无 CRSP、WRDS、PERMNO、加密货币数据抓取、付费数据接口或券商及实际下单代码。使用 `auto_adjust=False` 的开盘、收盘和分派。缓存中 SPY 无拆分，BIL 的反向拆分用同一拆分归一化口径计算收益。`Adj Close` 未入模（`strategy.py:54–56, 69–80, 119–135`）。 [yfinance 数据访问说明](https://ranaroussi.github.io/yfinance/) · [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)
- 月末收盘结束滚动估计，下月首个交易日开盘生效。利率按观测日期至少滞后两个自然日对齐，实际计息再取上一交易日对齐值。H.15 通常在美东 16:15 发布。固定天数处理了常规滞后，2020 年的补录实例超出该规则所覆盖的时间（`strategy.py:108–117, 184–190, 215–228`；`README.md:41`）。 [美联储 H.15 发布说明](https://www.federalreserve.gov/releases/h15/)
- 样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，承接持仓和现金。变体只运行样本内，默认参数固定，程序断言截断运行与全期样本内前缀逐项一致。样本外月度更新使用已发生的数据。留出期的日期和执行切分可核对，配置与日志无法证明研究者在定稿前从未看过历史样本外结果（`config.yaml:6–24`；`strategy.py:184–190, 215–223, 299–324`）。
- 原论文以连续时间模型分析比例成本下的交易边界。代码用离散日步长、对数终端效用、买卖对称费率和无杠杆约束进行月度滚动，并允许负估计风险溢价，均与 README 披露的改编口径相符。终端清算成本用于求边界，历史回测期末按收盘市值计量（`README.md:11, 23–27`；`strategy.py:138–180, 215–223, 252–255`）。原文以给定模型参数展示边界，当前日志报告历史绩效。 [Li、Qian 论文初稿](https://arxiv.org/html/2412.13669v1)

## 第二遍：滞后与幸存者偏差

- **收盘、填补和标签。** 单独复读执行路径后，确认尾随收益统计截至信号行，边界启用与信号行间隔至少一个交易日。成交用开盘价，当日收盘只进入成交后的估值和后续信号。代码对 ETF 行情没有前填或后填，也没有用未来收益当训练标签。BIL 的当日收益只进入统计（`strategy.py:69–80, 119–135, 184–190, 215–260, 264–269, 289–290`）。
- **发布时间。** 利率的 `pad` 只向截止日前查找观测日期，现行历史快照仍可把事后补录塞回旧日期。以 ALFRED 历史版本复核的 2020-08-24 现金计息是实际反例。分派按除息日及开盘价计算，缓存缺少公告时戳和支付日的逐事件核对（`strategy.py:60–75, 108–117, 225–230`）。
- **存续、成立及成分。** 预热日期晚于 SPY（1993-01-22）和 BIL（2007-05-25）的成立及上市日期。本份缓存覆盖预热至期末，两只 ETF 在所审期间持续存续。策略读取 ETF 本身的历史价格，无事后指数成分回填、全样本排序或成分筛选。历史交易者可以在区间内指定这两个当时已上市的标的。代码未给出能实时重建的资产筛选规则，也没有退市替换机制，结论仍受固定存续标的选择约束（`config.yaml:2–10`；`strategy.py:49–57, 101–106, 283–285`；`README.md:47`）。 [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `strategy.py:225–247` 先按成交日开盘价估值既有 SPY 份额，再根据滞后的边界、开盘现金及持仓价值、扣费和资金约束，求有符号成交额 `fill`，并用 `quantity = fill / open_price` 得出份额。由此确定的成交金额、份额和成交后持仓均只用成交日开盘或更早的价格。当天收盘价首次参与交易循环的计算是 `strategy.py:252–255` 的日终市值及收益，且 `previous_value` 只用于计算收益。此项核对的是价格时点，现金利率的历史版本问题见首项。

## 参数敏感性

- 默认主参数为 252 交易日漂移及方差估计窗、504 交易日期限、401 点权重网格、9 节点 Gauss–Hermite 求积、佣金 5 基点和滑点 3 基点。策略月更边界、信号滞后一交易日，FRED 名义滞后两自然日（`config.yaml:11–24`；`strategy.py:138–180, 184–190`）。
- 官方日志仅在样本内测试默认、210 日窗、294 日窗、双倍摩擦、801 点网格这 5 组。改估计窗后，年化收益约在 8.96% 至 9.40%，未扣 BIL 的夏普约在 0.715 至 0.719。年化换手在短窗约 1.071、默认约 0.618、长窗约 0.476，成交笔数依次为 44、68、30。样本内总量绩效对这两次窗口扰动变化较小，交易频次与换手更敏感。滚动漂移变化可经权重边界放大为仓位变化（`strategy.py:138–149, 171–190, 228–245`）。
- 双倍摩擦的样本内年化收益从约 9.35% 降至 9.30%，年化换手略降，成交仍从 68 增至 71 笔。细网格的年化收益几乎不变，成交同样增至 71 笔。收益相近仍可能对应不同成交路径。期限、求积节点、月更频率、利率滞后和组合参数扰动均无日志证据。脆弱性判断限于现有样本内单因素试验。本审查未另跑全样本、未做探针，也未用样本外结果选参。

## 建议

先按 FRED 的历史版本及可用时间对齐利率。在信号截止和隔夜计息起点只使用当时已发布的观测，并用 2020-08-21 至 2020-08-25 的缺值与补录作回归用例。将 README 的收盘价扰动检查补成可重复用例，直接对比开盘成交额、份额和成交后持仓。修正后保留原定切分及参数，由编排器重新生成正式日志与报告。
