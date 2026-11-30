# 824_optimizing_portfolio_performance_through

仅用于研究，待审查。

## 论文与策略

Keon Vin Park (2025), *Optimizing Portfolio Performance through Clustering and Sharpe Ratio-Based Optimization: A Comparative Backtesting Approach*（C384，CC BY 4.0）。[论文](https://arxiv.org/abs/2501.12074)

论文使用 Yahoo Finance 的十只标普 500 成分股日线，以 2010–2019 年的数据进行 K-Means 聚类，并用 SLSQP 求解各簇的纯多头最大夏普组合。论文在 2020 年至 2024 年初的测试期比较各簇与等权组合，并根据测试期表现选出重点展示的簇。正文将分组依据描述为历史对数收益及其相关性。数据可用性部分另列了 Kaggle 的标普 500 数据集。[论文全文](https://arxiv.org/html/2501.12074v2)

本策略将聚类与簇内优化用于跨资产 ETF。每月首个交易日收盘后取最近 252 个日收益，把每只 ETF 的对数收益序列分别中心化并按标准差缩放，再用三簇 K-Means 分组。簇内以同一窗口的算术日收益均值和 Ledoit–Wolf 收缩协方差计算纯多头最大夏普权重，优化目标沿用论文代码示例中的零无风险利率。若簇内均值全部非正，持有该簇内历史夏普最高的一只 ETF。每簇分得同等预算，规则在整个回测中固定。

## 开源同类实现

独立编写策略代码。论文作者发布的独立代码仓库或完整复现包未找到。检索词包括 `"2501.12074" "Keon Vin Park" GitHub code portfolio clustering replication`、`"Keon Vin Park" "Optimizing Portfolio Performance" code replication github notebook PyPI`、`github KMeans clustering portfolio optimization maximum Sharpe notebook K-means assets Python open source ETF` 和 `QuantConnect Quantopian tutorial KMeans ETF clustering Sharpe ratio portfolio optimization notebook`。

- skfolio（BSD-3-Clause）。阅读 NCO 教程和源码，参考其把分簇、簇内权重和簇间预算分开处理的设计。教程对簇间模型使用交叉验证生成的簇收益，本策略采用预先固定的等簇预算，也未使用教程自带数据。[教程](https://skfolio.org/auto_examples/clustering/plot_4_nco.html) · [源码](https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/cluster/_nco.py) · [PyPI](https://pypi.org/project/skfolio/)
- PyPortfolioOpt（MIT）。阅读 `max_sharpe` 的目标变换和求解前的可行性检查。它要求至少一只资产的预期超额收益为正。本策略在此情形下用非负最小二乘求等价的切点方向，并为全部均值非正的簇规定单资产解。[源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html) · [项目及许可证](https://github.com/PyPortfolio/PyPortfolioOpt)
- yfinance（Apache-2.0）提供 Yahoo Finance 日线与公司行动。参考缓存配置文档，将库的临时辅助缓存也放在 `data_cache/` 内。[项目及许可证](https://github.com/ranaroussi/yfinance) · [缓存文档](https://github.com/ranaroussi/yfinance/blob/main/doc/source/advanced/caching.rst)

## 数据与成交规则

- 唯一行情来源为 Yahoo Finance，经 `yfinance` 下载日线。资产池为 SPY、IWM、EFA、EEM、IEF、TLT、LQD、GLD、DBC、VNQ。BIL 只用于计算超额夏普。下载范围为 2008-01-01 至 2025-12-31。首个绩效交易日为 2010-01-04，样本内截至 2019-12-31，样本外为 2020-01-01 至 2025-12-31 的交易日。分界处延续仓位与现金。
- `auto_adjust=False` 保留 Yahoo 的拆分调整开盘价、收盘价和公司行动。策略以拆分调整价为基础，按除息日开盘将现金分配及资本利得分配再投资，逐日构造总回报开盘和收盘指数。缓存保存 yfinance 原始返回表的 CSV 和 UTC 下载时间，分配及价格加工均在读入之后进行。
- 月初首个交易日收盘后产生信号，默认在下一交易日开盘成交。先按开盘价卖出并扣除费用与滑点，再按开盘价和可用现金同比例缩减买量。新增头寸自成交开盘起计入收益。每边费用 2 bps、滑点 3 bps，均乘以所成交的开盘名义金额。现金收益设为零。基准为同一资产池每月等权，采用相同的成交与成本规则。
- 年化以 252 个交易日计。超额夏普以组合日收益减 BIL 总回报日收益计算。换手率为买卖双边开盘名义金额占交易前组合价值的日均比例再年化。交易次数逐 ETF 成交方向计数。

## 运行与稳健性

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。回测打印分期指标与 `RESULTS_JSON`。

`PARAM_COMBOS_TRIED: 6`（含主规格）。五个样本内检查逐项修改主规格，窗口改为 210 或 294 个交易日，簇数改为 2 或 4，或将每边费用和滑点各加倍。所有替代规格使用相同的样本内绩效日期，且主规格由配置固定。

## 前视偏差自查

- 信号滞后。滚动聚类与优化只读取信号日及其之前的收盘收益。延后一交易日，在成交日开盘才确定数量，成交日收盘只用于估值。
- 数据时点。使用日线和按供应商记录的除权日生效的分配，无宏观时间序列、财报或成分股公告作为输入。BIL 当日收益只用于事后计算指标。
- 拆分与复权。按单只 ETF 的相邻价格比和当日分配重建总回报，历史拆分价格的共同缩放因子在相邻比率中抵消。开盘指数只依赖上一交易日收盘指数、上一交易日供应商收盘价、当日开盘价与当日除权分配。
- 样本隔离。每个稳健性规格仅运行截至样本内末日的行情。样本外按预设参数逐期用已发生的收益重新拟合，不依据测试期表现选择簇或参数。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池是事后确定的。样本集中于持续存续的美国上市基金，无法代表历史上可获得的全部资产或消除存续偏差。
- 样本外分界借鉴论文，仍是回顾性划分。论文发表后的数据也在本次历史回测中。无独立前瞻测试。
- 假设能在公开日线开盘价附近按比例使用碎股，同一开盘卖出所得立即可用于买入。固定费用和滑点无法覆盖开盘竞价深度、冲击、结算、税费或部分成交。除息日开盘再投资简化了实际支付时点和再投资成交。
- Yahoo 历史价格与分配数据可能修订，缓存只有单次下载快照。分配采用供应商记录的生效日，未取得当时的公告时间存档。联表检查可发现单只基金的缺行，但没有独立交易所日历来检测所有基金同时缺失的交易日。
- 论文的原始股票池、固定训练期权重、SLSQP 权重及逐簇对照均未复现。滚动跨资产组合、均等簇预算、收益处理、协方差收缩和成本是本研究的设定。样本内敏感性只覆盖少数单参数变动。
- 样本均值噪声、簇重划和每日估计相关性变化可能引发权重跳变与集中风险。股债相关性可能突变，商品期货 ETF 还有展期和抵押品风险。BIL 带有基金费用和价格波动，超额夏普仅把它作为短债代理。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
