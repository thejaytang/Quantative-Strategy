# REVIEW（Codex 自审）— 705_doubly_robust_mean_cvar_portfolio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-27 19:21:39 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/705_doubly_robust_mean_cvar_portfolio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录显示 2026-11-27 19:17:06 CET 开始，运行 15 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/705_doubly_robust_mean_cvar_portfolio_self/codex_rerun_logs/rerun_20261127_191734.log` 的 SHA-256 为 `b98d30dab73992acdbe2712a3f1c390c5b48fba97a1a5dafe0e8e297a4647535`，与 `backtest_results.md` 一致。本会话复用该官方复跑日志。

## 数字核对

`backtest_results.md:8–9` 的哈希和全样本交易数均一致，`backtest_results.md:15–30` 的日志块与官方复跑日志逐字节相同。样本内 230 笔、样本外 276 笔，合计 506 笔。两段和全样本的指标行及基准行均与末行 `RESULTS_JSON` 一致。`strategy.py:203–209` 按持仓金额的实际模拟变化计数，`strategy.py:332–333` 要求两段均有模拟成交。

```text
ROBUSTNESS (IS only)
  mean_confidence=0.90: {"cagr": 0.04763454236814835, "ann_vol": 0.07539976380713252, "sharpe": 0.6549643864709503, "sharpe_excess": 0.6047441640113833, "max_drawdown": -0.10677888826558912, "total_return": 0.3215952266082356, "turnover": 1.3615100862784388, "n_trades": 230}
  mean_confidence=0.99: {"cagr": 0.047634542368145016, "ann_vol": 0.07539976380713267, "sharpe": 0.6549643864709398, "sharpe_excess": 0.6047441640113729, "max_drawdown": -0.10677888826559345, "total_return": 0.32159522660821005, "turnover": 1.361510086278433, "n_trades": 230}
  cost_bps=4, slippage_bps=6: {"cagr": 0.04620905186422264, "ann_vol": 0.07539496571505543, "sharpe": 0.6369385086092086, "sharpe_excess": 0.5867403414622591, "max_drawdown": -0.10722457917455541, "total_return": 0.3108564560347542, "turnover": 1.3613248324547527, "n_trades": 230}
LOOKAHEAD_SELF_CHECK signal_lag: trailing closes only, earlier than fill open
LOOKAHEAD_SELF_CHECK availability: prior-session prices for signals, BIL for ex-post metrics only
LOOKAHEAD_SELF_CHECK adjustment: price ratios cancel adjustment factors common to both endpoints
LOOKAHEAD_SELF_CHECK split: IS-only variants, fixed default carries positions into OOS
PARAM_COMBOS_TRIED: 4
IS 2013-01-02 to 2018-12-31: {'cagr': 0.047634542368148125, 'ann_vol': 0.07539976380713262, 'sharpe': 0.6549643864709441, 'sharpe_excess': 0.6047441640113771, 'max_drawdown': -0.10677888826558968, 'total_return': 0.32159522660823403, 'turnover': 1.361510086278321, 'n_trades': 230}
OOS 2019-01-02 to 2025-12-31: {'cagr': 0.15858936994112272, 'ann_vol': 0.12244515861909618, 'sharpe': 1.2638097387621239, 'sharpe_excess': 1.0576220341486926, 'max_drawdown': -0.20988671676570592, 'total_return': 1.7957093705483262, 'turnover': 0.5110373644211169, 'n_trades': 276}
FULL: {'cagr': 0.1059638151750677, 'ann_vol': 0.10345369812421679, 'sharpe': 1.0255159562312701, 'sharpe_excess': 0.877413225945391, 'max_drawdown': -0.20988671676570603, 'total_return': 2.6947961591006004, 'turnover': 0.9037633002022724, 'n_trades': 506}
BENCHMARK: {'name': 'equal_weight_monthly', 'cagr': 0.12033363186552193, 'ann_vol': 0.11662403740235873, 'sharpe': 1.0329162651518922, 'sharpe_excess': 0.9013172564703636, 'max_drawdown': -0.2340558815316408, 'total_return': 3.3685862822322603, 'turnover': 0.18479673293564108, 'n_trades': 780}
```

## 主要问题

1. **中｜固定资产池存在幸存者与选择偏差**（`config.yaml:2`，`strategy.py:61–72`，`README.md:38`）。五只 ETF 由事后已知存续且历史齐全的产品构成。结果仅覆盖该池，缺少当时可执行的筛选规则和退市处置。等权基准共享同一资产池，故也共享这项限制。
2. **中｜开盘成交与现金可用性采用简化假设**（`strategy.py:189–210`、`strategy.py:219–227`，`README.md:24–25`、`README.md:31`、`README.md:38`）。模拟按各标的日线开盘价同步确定金额和成交，允许分数份额，滑点按固定费率扣除。开盘报价的先后、可成交深度、冲击、税费及分配的实际到账时间均未建模。
3. **低｜整日缺行可能静默改变调仓日**（`strategy.py:61–72`、`strategy.py:162–179`）。校验能拦截已存在日期行上的缺价，但未按交易所日历核对整日是否缺失。如果数据源漏掉所有标的的同一交易日，收益窗口会跨过该日，漏掉月初首个交易日时调仓会顺延。此次日志与缓存检查未发现单元格缺价，未逐日对照交易所日历。
4. **低｜复跑路径记载有差异**（`backtest_results.md:5–8`）。结果文档登记的是原策略目录下的命令和日志路径，编排器提供的复跑位置为审查副本。副本中的 `logs/run_20261127_191706.log`、提供的复跑日志、文档内的日志块逐字节一致，退出码、耗时和哈希记录一致。

实现沿用论文定理 1 的联合目标结构，兼顾多阈值 CVaR 的最大相对偏离和椭球内的最差均值。按 `README.md:7–16` 改用日频 ETF 情景，以等权样本均值为名义收益下限，并对参考 CVaR 的归一化分母设下限，用切平面近似求解（`strategy.py:87–150`）。PyPortfolioOpt 的单尾参考问题和 Riskfolio-Lib 的椭球项属于建模参考，运行时由 SciPy 求解。论文 §5.3 的 R/R 采用年化复利收益除以年化波动率，本回测夏普采用日均收益与日波动率年化（`strategy.py:232–244`）。[原论文](https://arxiv.org/pdf/2309.11693) · [PyPortfolioOpt 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [Riskfolio-Lib 源码](https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html#Portfolio.wc_optimization)

## 数据与滞后

- 唯一的行情来源是 yfinance 获取的免费公开 Yahoo Finance 日线，运行时优先读取本地缓存。审查副本的缓存字段和抓取时间与配置及日志一致。配置池为 SPY、XLK、XLF、AGG、GLD，BIL 仅作超额夏普参考。执行路径无 CRSP、WRDS、PERMNO、付费行情、加密资产查询、券商接口或下单代码（`strategy.py:22–28`、`strategy.py:38–59`、`strategy.py:281–300`，`config.yaml:2–9`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance/blob/main/README.md)
- 默认使用上一交易日收盘形成信号，于月初首个行情日开盘模拟调仓，首次建仓及等权基准也使用开盘。每笔买入、卖出的名义金额均计 2 bp 成本和 3 bp 滑点，合计扣除 5 bp，费用从开盘可用资金中预留（`config.yaml:14–17`，`strategy.py:160–185`、`strategy.py:189–209`、`strategy.py:272–273`、`strategy.py:317–322`，`README.md:24–25`）。
- 样本内截至 2018-12-31，样本外从 2019-01-02 起。代码在样本内运行椭球与成本变体，样本外使用配置中的默认参数，并以截至上一交易日的滚动窗口更新目标，持仓连续跨越分界。样本外结论基于本次历史回测的时间切分（`config.yaml:5–20`，`strategy.py:294–295`、`strategy.py:301–330`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 逐段复查从缓存、信号窗口到开盘模拟的分支。`returns[j]` 在第 `j+1` 行收盘结束。默认 `signal_idx = fill - 1`，切片最后一个收益正好截至成交前一交易日收盘，后续收益不进入均值、协方差或尾部情景。开盘模拟先成交，随后用当日收盘估值。未见同日收盘信号以同一收盘价成交，或未来标签进入信号（`strategy.py:160–185`、`strategy.py:219–227`、`strategy.py:262–263`）。
- **报价填补与发布滞后。** 现有日期行上缺价或无效价格直接报错，无向前、向后填补。信号只用已完成交易日的价格，无需匹配宏观或财报发布日期。BIL 收益只传给事后指标计算。复权开盘与收盘使用同日调整比例，此后事件对比值两端施加的共同因子会抵消。Yahoo 的常规除息因子基于除息日前价格，分配采用除息日总收益代理。单一事后行情快照无法追溯逐日发布和更正时点（`strategy.py:46–72`、`strategy.py:162–182`、`strategy.py:220–225`、`strategy.py:232–244`、`strategy.py:299–300`，`README.md:30–31`）。[yfinance 复权源码](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py) · [Yahoo 复权方法](https://hk.help.yahoo.com/kb/finance-for-web/sln28256.html)
- **上市、退市与成分。** 发行方资料显示五只配置 ETF 与 BIL 在预热期开始前均已上市，缓存从预热期首日即有各标的开收盘。执行路径直接使用 ETF 报价，未以事后指数成分回建历史。固定池事后选取，且缺少当期入池、退出和退市回报规则，因而尚无证据表明这份名单可由当时信息重复选出（`config.yaml:2–9`，`strategy.py:61–72`、`strategy.py:285–293`，`README.md:38`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [XLK](https://www.ssga.com/mainfund/XLK) · [XLF](https://www.ssga.com/mainfund/XLF) · [AGG](https://www.ishares.com/us/products/239458/ishares-core-u-s-aggregate-bond-etf-agg) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:219–223` 以旧仓上日收盘金额乘以「当日开盘价 ÷ 上日收盘价」得到旧仓开盘金额，并连同已有现金及滞后目标权重传给 `fill_open`。该函数按开盘资金和双边费用二分求出可投资余额，再按目标权重得出新仓开盘金额。新旧开盘金额之差除以当日开盘价，即隐含的复权分数成交量（`strategy.py:189–210`）。

成交日收盘在本次换仓完成后才用于更新持仓估值。单独改变成交日收盘行情而保持开盘及此前输入固定，只会改变当日收盘估值和后续状态，本次成交金额、隐含份额和扣费后的目标余额都不受影响（`strategy.py:220–228`）。

## 参数敏感性

- 主参数为 1,260 个交易日的窗口、95% 至 99% 的五个 CVaR 置信水平、默认 95% 的均值椭球置信水平、月度开盘调仓、一个交易日信号滞后，以及 2 bp 成本和 3 bp 滑点。固定资产池、等权名义均值下限和参考 CVaR 分母下限也影响解（`config.yaml:2–20`，`strategy.py:87–120`、`strategy.py:160–185`）。
- 官方日志的 `PARAM_COMBOS_TRIED: 4` 包括默认配置、样本内 90% 与 99% 均值椭球和样本内双倍执行摩擦。两个椭球变体与默认样本内的 CAGR、夏普和换手仅有浮点量级差异，三者均为 230 笔。这说明本次样本内汇总指标在所试范围内对椭球半径不敏感，日志未提供逐期权重用于比较。双倍摩擦把样本内 CAGR 从约 4.76% 降至 4.62%，夏普从约 0.655 降至 0.637，仍为 230 笔（官方日志第 3–6、11–12 行，`strategy.py:301–315`）。
- 最高置信水平受少数极端日主导，极端日进出窗口可能切换起约束作用的尾部。长窗对结构变化反应较慢，固定池允许单券满仓。官方日志没有对窗口、尾部网格、资产池、调仓频率或滞后进行扰动，样本内两类压力结果不足以判断这些设定的稳健性（`strategy.py:118–140`、`strategy.py:164–185`，`README.md:38`）。全样本策略波动和回撤幅度低于同池等权，CAGR 与夏普也较低。基准只披露全样本指标（官方日志第 14–15 行，`strategy.py:324–331`）。
- 本会话仅用官方日志和代码判断敏感性，未运行额外回测或探针，未用样本外结果选择参数。

## 建议

1. 归档初始资产池的选择依据与当时可得的基金资料。若要评价资产筛选效果，先定义按当日信息可执行的入池及退出规则，并记录清盘和退市回报。
2. 用交易所日历校验行情日期，留存可复核的公司行动时间戳。若需评估开盘执行误差，可在样本内单独检验分配到账假设和开盘后延迟成交的影响。
3. 后续参数检验先在样本内登记少量窗口及尾部设定，并报告持仓集中度、换手和等权基准的同区间指标。现有默认参数的评审以本次官方日志为准。
