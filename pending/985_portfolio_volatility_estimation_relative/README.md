# 985_portfolio_volatility_estimation_relative

已回测。新策略，待审查。仅作研究。

## 研究思路

在固定美股大盘股样本中，用成交额占比与日内 OHLC 构造市场截面内蕴熵（CSIE），对比个股及 SPY 的时间序列内蕴熵（IE）与它的共变。每月只选过去收益达到 SPY、且相对熵风险在 SPY 门槛之内的股票。检验的是这两道历史筛选能否迁移到下一持有期。

## 论文与改编

- Portfolio Volatility Estimation Relative to Stock Market Cross-Sectional Intrinsic Entropy，Claudiu Vinte、Marcel Ausloos，2023，CC BY 4.0。[arXiv 原文](https://arxiv.org/abs/2303.09330) · [期刊全文](https://www.mdpi.com/1911-8074/16/2/114)
- 原论文 §2–4 使用 EODData 的 NYSE、NASDAQ 日频全市场档案（2001-01-01 至 2022-10-28），分别研究多个固定长度区间及 2001–2021 年度，并在每个区间内同时观察收益和筛选结果。数据可向作者申请，原始全市场档案及处理软件未公开。论文也指出行业、财务、团队等公司层面因素以及进一步的组合优化需要另行研究。[期刊全文](https://www.mdpi.com/1911-8074/16/2/114)
- 本策略采用式 (15)–(23)、算法 1 及式 (25) 的输入和筛选。每日以收盘价乘成交量近似成交额，计算成交额占比的熵权，按论文系数组合开收盘变化与高低价交叉项，得到有符号的 CSIE，再作 10 日向后均值。个股及 SPY 的 IE 采用配套论文的隔夜、开收盘和区间三项及绝对值，其中隔夜项在对应前一日成交量窗口内归一化。每股和 SPY 各自以过去 125 个交易日的 IE 对相同的市场 CSIE 计算协方差除以市场 CSIE 方差。选取 beta 大于零且不超过 SPY beta、同期累计总收益不低于 SPY 的股票，按 beta 从低到高最多取 15 只，目标等权。空集合时目标为现金。
- 125 日及 10 日来自原论文的短窗口案例，15 只是论文图中展示上限，本实现把它用于组合。固定的 50 只大盘股近似市场，每日截面至少有 20 只有效标的，以 SPY 近似指数，滚动信号用于下一次开盘，股息纳入收益。原论文另算了筛中组合本身的 CSIE beta，本实现省略该诊断。[期刊全文](https://www.mdpi.com/1911-8074/16/2/114)
- IE 配套来源为 A Volatility Estimator of Stock Market Indices Based on the Intrinsic Entropy Model，Claudiu Vințe、Marcel Ausloos、Titus Felix Furtună，2021，CC BY 4.0，式 (23)–(27)。[期刊全文](https://www.mdpi.com/1099-4300/23/4/484)

## 开源同类实现

- 精确 CSIE 交易或复现代码：none found。核对了论文的数据与软件声明，并在 GitHub、PyPI、教程、复现包及 QuantConnect／Quantopian 风格笔记本中检索了论文全名、`cross-sectional intrinsic entropy Vinte Ausloos code`、`intrinsic entropy OHLCV Python CSIE`、`cross sectional intrinsic entropy notebook QuantConnect Quantopian`。
- volstats（MIT）。读了 Yang–Zhang 和 Rogers–Satchell 的 Python 实现，参考了隔夜开盘相对于前收盘的时间对齐，以及用日内价格比构造区间项。这里用两篇论文的简单价格比、成交量熵权与 beta 门槛，独立编写，未复制其代码。[GitHub 源码](https://github.com/BayesianBets/volstats/tree/main/volstats) · [PyPI](https://pypi.org/project/volstats/) · [许可证](https://github.com/BayesianBets/volstats/blob/main/LICENSE)
- TTR（GPL-2.0-or-later）。读了其 OHLC 波动率实现，对照 Yang–Zhang 的 1.34 系数及向后窗口。其估计基于对数收益方差，本实现使用论文的内蕴熵项，并自行实现月度筛选与开盘撮合。[源码](https://github.com/joshuaulrich/TTR/blob/master/R/volatility.R) · [许可证](https://cran.r-project.org/web/packages/TTR/index.html)

## 数据、回测与撮合

- 数据仅来自 Yahoo Finance。通过 yfinance 取得日频 OHLC、成交量和公司行动，使用 `auto_adjust=False`，按原始返回表序列化为 CSV 缓存，首行记录抓取时间。yfinance 为 Apache-2.0。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance 许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 2009 年用于预热，回测 2010-01-04 至 2025-12-31。样本内到 2023-03-16，样本外从 2023-03-17 起。分割按论文预印本日期追溯设定，样本外承接样本内的组合及信号历史。
- 成交、估值使用 Yahoo 的拆股调整价和对应拆股调整份额。截面成交额以未按股息调整的收盘价乘同口径成交量近似。收益按 `(收盘价 + 每股分派) / 前收盘价 - 1`，隔夜 IE 项以当日开盘价加当日每股分派与前收盘比较。组合把前一收盘仍持有的份额对应的分派计入除息日收盘现金。SPY 买入持有基准按首日开盘建仓，其后以日度总收益复利，成本为零。BIL 日度总收益仅用于事后计算超额 Sharpe。策略闲置现金不计息。
- 每月首个 SPY 交易日按此前第 1 个交易日收盘后的信号调仓。日线及成交量在该日收盘后才用于信号。用调仓日开盘价确定数量，先卖后买，买单总额受含费现金约束。每笔买卖按开盘名义金额扣 5 bp 手续费及 5 bp 不利滑点。开盘缺价时该标的不成交，已持有部分沿用最近可用价估值直到得到新价。
- 运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。换手为年化双边成交名义金额除以成交前组合价值，交易笔数按发生实际成交的标的与日期计数。零波动导致的未定义 Sharpe 输出为 JSON `null`。

## 稳健性与前视自查

- 默认组合源自论文参数，另做五组单因素样本内敏感性，总计 6 组。比较 100／150 日 beta 与收益回看、8／12 日熵窗口，并将手续费、滑点各提高至 10 bp。所有替代组合仅运行至样本内结束。样本内的独立默认运行还用于核对完整运行的样本内路径。
- 信号与可用时间：滚动窗口只包含对应收盘及之前的日线，按交易日滞后至月初开盘。当天的收盘价、最高价、最低价和成交量均不参与当天撮合；BIL 不影响仓位。公司行动只在对应除息日应用。
- 拆股与调整：未来拆股把更早的价格和成交量以相反倍数换单位，成交额与同口径收益比不变，同一标的窗口内的成交量占比不变。在样本内数据模拟拆股与并股换单位后，月度目标和日收益路径一致。份额数量在整个回测中统一用 Yahoo 的报价单位表示。
- 样本隔离：无全样本拟合和参数搜索，信号每次重新用向后窗口估计。完整运行的样本内目标与收益路径必须与仅输入样本内数据时一致。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池是事后挑选的固定大盘股样本，存在幸存者及成分选择偏差，缺少历史成分、退市及退市收益。部分公司经历分拆、重组或代码变更，Yahoo 的连续序列可能不能反映当时可获得的完整历史。
- 固定池的 CSIE 受少数高成交额标的主导，个股也会影响其自身比较的市场因子。ETF 成交量与论文中指数及全市场数据的定义不同。原文基于同区间收益筛选，本文仅检验滞后规则，未复现全市场覆盖、年度表、组合级 beta 与原文样本。[期刊全文](https://www.mdpi.com/1911-8074/16/2/114)
- 样本外分割为事后设定，两个区间都来自同一批历史快照。Yahoo 可能回修 OHLC、拆股、成交量和分派数据，没有逐时点版本。对拆股的中性依赖 Yahoo 的价格、量与分派使用一致的调整单位。
- beta 是对有符号的 CSIE 的敏感度，可能随窗口、行情和构成而变化。严格门槛可能使组合集中于一两只股票或连续持有现金，收益门槛本身具有趋势暴露。缺少行业限仓、个股基本面和容量约束。
- 开盘成交、碎股份额、即日卖出资金可用、除息日收盘发放现金、零闲置现金利率及固定 bps 均为模拟近似。未模拟真实派息日、拍卖排队、冲击、税费和买卖限额。缺价时延用最后价格可能低估风险。SPY 买入持有基准按零成本计量。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
