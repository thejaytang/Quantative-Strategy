# 998_ risk_analysis_of_passive_portfolios

研究回测，待审查。对八只印度大盘股定期恢复等权，以跟踪 Nifty 50 的市值加权 ETF 为基准。研究问题是降低单股权重上限后，组合的市场风险、残差风险与尾部损失如何变化。

## 论文与实现

Risk Analysis of Passive Portfolios，Sourish Das，2024，CC BY 4.0。[论文](https://arxiv.org/abs/2407.08332) · [全文](https://arxiv.org/html/2407.08332v1) · [许可证](https://creativecommons.org/licenses/by/4.0/)

原文第 4 节将组合方差分为市场因子与残差两部分。在残差不相关且方差有界的假设下，最大权重越小，残差方差上界越低。等权最小化这项上界。个股残差方差不同时，等权仍可能偏离残差方差最小的配权。第 6 节比较固定 Nifty 权重、固定等权与仅用战前数据确定的做多 Markowitz 权重。作者的 R 示例从 Yahoo 下载 `^NSEI` 和印度股票复权收盘价，在 2021 年 8 月至 2022 年 8 月以两周为间隔取价，两个区段分别用 13 和 14 个收益观测估计 50 只股票的协方差，因此需要正则化。表中的固定权重风险比较省略了交易成本与逐日成交路径。[论文全文](https://arxiv.org/html/2407.08332v1) · [作者的 R 示例](https://github.com/sourish-cmi/quant/tree/main/Chap_Risk_Anal_of_Passive_Portfolio)

本实现保留 `1/N` 为默认目标，按月恢复等权；两次调仓之间允许权重随价格漂移。复现风险分析时，报告入侵前及入侵后首六个月的卢比日收益年化波动率、经验 95% VaR 与预期损失 ES。每段末另用过去 63 个交易日和等权目标计算正则化协方差、边际风险贡献 MCTR 和成分风险贡献 CCTR。收缩目标是与样本协方差具有相同平均方差的单位矩阵倍数，权重沿用论文的后验众数混合公式，并将先验自由度在较长样本时保持为正。单因子回归以 NIFTYBEES 日收益为市场代理，报告贝塔和残差方差占比。风险估计只用于诊断。IS 内另用同一收缩协方差做滚动、仅做多的全局最小方差对照，其目标不依赖历史均值。[公式与研究设计](https://arxiv.org/html/2407.08332v1)

## 开源同类实现

检索了 `"Risk Analysis of Passive Portfolios" "2407.08332" GitHub`、`"Chap_Risk_Anal_of_Passive_Portfolio" sourish github`、`GitHub Nifty equal weight portfolio backtest yfinance rebalancing open source notebook`、`PyPI bt equal weight RunMonthly` 和 `QuantConnect Quantopian EqualWeightingPortfolioConstructionModel`，覆盖作者代码、复现项目、教程、Python 包及量化平台示例。以下来源用于对照，策略代码独立编写。

- **Sourish Das 的 R 示例（AGPL-3.0）**。阅读 Yahoo 数据获取、战争样本切分、协方差收缩与风险贡献段落，采用论文中的收缩与风险归因思路。改用日线、统一按 252 日年化，并在每个区段用同一目标组合的权重乘以 MCTR。作者示例的两周期取样与年化因子不同口径，且部分 CCTR 计算乘了另一组合的权重。本实现使用独立的交易模拟、公开 ETF 基准及预先给定的历史股票代理池。[R 示例](https://github.com/sourish-cmi/quant/tree/main/Chap_Risk_Anal_of_Passive_Portfolio) · [许可证](https://github.com/sourish-cmi/quant/blob/main/LICENSE)
- **Ishaan Seth 的 Nifty 50 滚动比较（MIT）**。阅读 `walkforward.py`，参考截取尾随窗口、让权重自然漂移及区分总收益与摩擦的做法。该项目采用动态成分及当日收盘执行，本实现采用固定股票池及后续开盘执行。未使用该项目的历史成分、数据或输出。[源码](https://github.com/ishaanseth/nifty50-portfolio-construction/blob/master/walkforward.py) · [许可证](https://github.com/ishaanseth/nifty50-portfolio-construction/blob/master/LICENSE)
- **bt（MIT）**。对照 `RunMonthly`、`WeighEqually` 和 `Rebalance` 的教程与实现，确认日历判定、目标配置和执行可各自检查。此处按已发生的月份切换产生收盘目标，显式延后执行，并在开盘预留双边摩擦。[项目](https://github.com/pmorissette/bt) · [源码教程](https://pmorissette.github.io/bt/_modules/bt/algos.html) · [PyPI](https://pypi.org/project/bt/) · [许可证](https://github.com/pmorissette/bt/blob/master/LICENSE)
- **QuantConnect 等权模型说明**。只读查阅。其默认按有效信号配权，本研究用固定名单与日历周期。说明页未标注独立许可，所述 LEAN 实现为 Apache-2.0。[模型说明](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models) · [LEAN 许可证](https://github.com/QuantConnect/Lean/blob/master/LICENSE)

## 数据、样本与成交

- 行情只使用 Yahoo Finance 免费日线，通过 `yfinance` 获取。股票池固定为 `AXISBANK.NS`、`DRREDDY.NS`、`HDFCBANK.NS`、`ICICIBANK.NS`、`INFY.NS`、`RELIANCE.NS`、`TCS.NS`、`WIPRO.NS`。为覆盖银行、软件、制药和能源，从回测开始前 Yahoo Finance 已报道的印度大盘股中选取这些名称。`^NSEI`、基准 ETF 及各股票任一有开盘报价即识别为 NSE 交易日，包括指数快照遗漏但股票有报价的特别交易时段。原始下载表完整序列化为 `data_cache/` 下的 CSV，首行记录实际获取时间。缓存保持原始列和缺值。[股票资料一](https://finance.yahoo.com/news/sensex-gains-more-250-points-052224871.html) · [股票资料二](https://finance.yahoo.com/news/3-top-indian-stocks-buy-131500466.html) · [股票资料三](https://finance.yahoo.com/news/heres-why-india-etfs-soaring-185506301.html) · [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance)
- 下载自 2019-10-01。IS 为 2020-07-01 至 2022-02-23，OOS 为 2022-02-24 至 2025-12-31。跨分界延续原有仓位和现金。压力窗口分别为 2021-08-24 至 2022-02-23 和 2022-02-24 至 2022-08-23，事件日用于事后分段。
- 每个调仓周期的首个交易日收盘发出目标，下一个 NSE 交易日开盘根据已有数量、现金与该开盘价计算分数股数量并模拟成交。基准 `NIFTYBEES.NS` 与策略同时开盘建仓一次，随后持有。买卖每侧分别收取 12 bp 成本和 5 bp 滑点。先计卖出所得，再扣买入支出，交易前留足摩擦。闲置现金收益为零。[基准行情](https://finance.yahoo.com/quote/NIFTYBEES.NS/history/)
- `auto_adjust=False`。印度股票和 ETF 的开盘与收盘使用 Yahoo 拆分调整量纲。旧仓于除息日开盘按下载的每单位现金分派入账，分派现金进入组合，普通拆分由历史报价反映。开盘数量不读取当日收盘、`Adj Close` 或两者的比值。`BIL` 使用含分派的复权收盘价，`INR=X` 使用卢比兑一美元汇率。正式指标以美元计量，汇率和 BIL 均取严格早于 NSE 当天日期的最近收盘，避免异地收盘时间错位。汇率和 BIL 仅用于计量。`sharpe` 以零为收益基线，`sharpe_excess` 取美元日收益与 BIL 日收益差的均值除以差值波动率，按 252 日年化。[BIL](https://finance.yahoo.com/quote/BIL/history/) · [美元兑卢比](https://finance.yahoo.com/quote/INR%3DX/history/)
- 年化换手为每日买卖名义金额之和占交易前开盘组合价值的均值乘以 252。交易笔数逐标的累计，包含建仓。各期回撤从该期初始价值开始观察。基准若单日缺收盘，则沿用前收；开盘缺值禁止模拟成交。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。默认月度等权，另在 IS 内运行两个月和三个月恢复等权、成本与滑点同时翻倍、月度滚动最小方差。Nifty ETF 买入持有是固定基准。默认月度规格在实验前设定；全部变体止于 IS 末日，正式结果始终按默认规格输出。
- **信号滞后**。逐笔检查信号到成交的交易日距离。开盘定量与资产收盘估值独立。最小方差对照仅用截至信号日收盘的 63 个交易日收益形成目标。
- **数据可用时点**。股票名称在开测前已有公开记录。使用日线和生效日分派，无财报、宏观或指数调入信息。日线收盘之后形成目标。美元参考价格用前一日期或更早的收盘。
- **拆分与复权**。成交和估值使用同一拆分调整量纲，分派按同一单位确认。对单个标的统一缩放价格和每单位分派，应得到相同的收益及成交金额。拆分因子未重复应用。
- **样本切分**。程序比较仅输入 IS 数据的默认路径和连续路径中的 IS 结果，要求逐日一致。OOS 在稳健性组合运行后才计量。划分是事后历史留出。

已回测，待审查。在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。年化指标及基准写到标准输出，风险诊断见 `RISK_JSON`，最后一行是正式 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池是研究时从样本前公开资料选取的固定代理截面。它集中在银行与软件，无法代表 Nifty 50 的完整历史成分，也无法消除事后样本选择与幸存者偏差。等权与 ETF 的比较同时含成分差异和权重差异。
- OOS 的事件分界为事后选定。战前复苏和其他经济事件都可能影响结果。两段压力样本的尾部观测很少，估计易受单日异常影响，无法识别战争因果效应。
- Yahoo 快照可修订，缺少历史发布版本。基准在 2025-10-24 缺报价，使用前收估值，令该日及下一次更新的基准日收益分布失真。基准预热期还有异常拆分量纲，早于首笔成交和所有基准风险窗口。2020-11-14 特别时段采用 Yahoo 的 ETF 收盘价，单日波动异常，保留供应商原值。以发行方或交易所数据核验这些行情仍有待进行。[Yahoo 历史行情](https://finance.yahoo.com/quote/NIFTYBEES.NS/history/)
- 模拟按统一开盘价、分数股及固定费率成交。忽略市场冲击、成交量约束、税费细目、实际交收和分派付款间隔。除息日即时将分派计入现金是总收益近似。分拆等复杂企业行动依赖 Yahoo 的历史价格映射，未跟踪收到的新证券。前一日期的汇率和 BIL 收盘使美元日收益与实际 NSE 收盘汇率不同步。BIL 具有基金费用与价格波动。
- 样本、频率、基准与原文均不同。原文的 50 股固定市值权重、两周对数收益、战前冻结的目标收益 Markowitz 权重、逆 Wishart 后验抽样、CAPM 自助法和有效市场检验未复现。滚动最小方差只在 IS 内作为对照；单因子残差还可能包含行业和其他共同因子，不能全归因于个股风险。[论文全文](https://arxiv.org/html/2407.08332v1)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
