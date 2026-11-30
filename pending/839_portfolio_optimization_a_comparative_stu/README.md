# 839 · 美国行业 ETF 的层次风险平价

研究用途。已回测，待审查。

## 论文与策略

**Portfolio Optimization: A Comparative Study**，Jaydip Sen, Subhasis Dasgupta，2023。arXiv 预印本采用非独占分发许可，正式出版章节采用 CC BY 3.0。[arXiv:2307.05048](https://arxiv.org/abs/2307.05048) · [预印本全文](https://arxiv.org/pdf/2307.05048) · [正式出版章节](https://www.intechopen.com/chapters/87767)

论文用 Yahoo Finance 日收盘价，为印度 NSE 的十个主题各选十只自由流通市值较大的股票。2018–2021 年用于构建权重，2022 年用于样本外评价。论文比较均值–方差组合、层次风险平价（HRP）和自编码器，并使用全训练期拟合权重来评价训练期。成分筛选日期在预印本方法段与行业结果段有出入，部分选股依据晚于训练期起点。原研究只保留一年测试数据，未给出逐笔成交和摩擦成本模拟。

本研究保留论文的 Ward 凝聚聚类、准对角排序和递归二分。在每月末用最近 252 个交易日的日总收益估计样本协方差和 Pearson 相关性。将中心化后的收益向量按其欧氏范数归一化后除以二，使 Ward 聚类使用的欧氏距离等于 `sqrt((1 − ρ) / 2)`。按树的叶序排列资产并递归折半，每组用逆方差权重估计子组合方差，两个子组的资金份额与各自方差成反比。目标只做多，权重之和为一。

用同一组美国行业 ETF 比较滚动 HRP 和均值–方差基准。基准在同一历史窗口用样本均值和协方差最大化以零为参考利率的估计夏普，约束同为多头且权重和为一。存在正预期收益时，先求单位预期收益的最小方差敞口，再归一化。所有样本均值非正时，选择估计夏普最高的单只 ETF。论文用随机权重模拟有效前沿，其理论部分以一个低波动组合为参考利率。本实现用确定性优化和零参考利率，采用月度重估、逐日持仓估值和费用模型，省略原文的自编码器和印度个股筛选。

## 开源同类实现

- **PyPortfolioOpt HRPOpt（MIT）**。阅读了相关距离、SciPy 叶序和递归折半中的子组合方差计算。该库默认使用单链接并只返回目标权重。本实现保留论文的 Ward 默认值，并以欧氏观测向量输入 SciPy，另外模拟滚动估计与次日开盘成交。独立编写实现。[GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/hierarchical_portfolio.py) · [源码文档](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/hierarchical_portfolio.html) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **López de Prado 的 HRP 示例**。作者网站标注 GNU GPL 并另列非商业使用限制。阅读了单链接、准对角排序及逆方差递归分配，用于理解 Sen 与 Dasgupta 引用的算法。示例用合成数据计算一次权重，本研究用实际行情滚动重估。仅参考方法。[作者软件页](https://www.quantresearch.org/Software.htm) · [HRP 示例](https://www.quantresearch.org/HRP.py.txt)
- **Quantopian 和 QuantConnect 讨论**。论坛内容未明确标注复用许可，仅阅读。Quantopian 示例在 ETF 上滚动比较多种风险配置，也讨论了协方差收缩。本研究保留样本协方差。QuantConnect 示例使用 Spinu 的风险平价目标，本研究使用论文的层次聚类路径。[Quantopian 讨论存档](https://quantopian-archive.netlify.app/forum/threads/hierarchical-risk-parity-comparing-various-portfolio-diversification-techniques.html) · [QuantConnect 研究笔记讨论](https://www.quantconnect.com/forum/discussion/8128/portfolio-optimization-research-amp-algorithm-for-better-workflows/)
- **其他检索结果**。skfolio（BSD-3-Clause）提供可替换的风险度量与滚动验证接口。本研究使用固定的方差度量和独立成交模拟。cottrell/hrp 是 López de Prado 示例的 NumPy 改写，仓库 README 有非正式的使用说明，上游许可适用范围未明确。两者仅作检索参考。[skfolio GitHub](https://github.com/skfolio/skfolio) · [skfolio PyPI](https://pypi.org/project/skfolio/) · [cottrell/hrp](https://github.com/cottrell/hrp)
- 原论文专用公开复现包为 none found。检索了论文全文和 arXiv 的代码入口、GitHub、PyPI 及研究笔记，使用 `"2307.05048" code github "Sen" portfolio replication notebook`、`"Portfolio Optimization: A Comparative Study" "Jaydip Sen" GitHub code`、`GitHub PyPI hierarchical risk parity HRP PyPortfolioOpt` 和 `hierarchical risk parity replication research Lopez de Prado HRP notebook Quantopian example github PyPI`。

## 数据与样本

- 所有行情来自 yfinance（Apache-2.0）下载的免费 Yahoo Finance 美元日线。标的为 2017 年公开招募说明书已列出的十只 Select Sector SPDR：XLB、XLE、XLF、XLI、XLK、XLP、XLRE、XLU、XLV、XLY。将资产池固定于起始批次，后来成立的基金不加入。BIL 日总收益仅用于事后计算超额夏普。[yfinance](https://github.com/ranaroussi/yfinance) · [2017 年基金招募说明书](https://www.sec.gov/Archives/edgar/data/1064641/000119312517021995/d281803d485bpos.htm)
- 2016-10-03 起取得预热行情。IS 为 2018-01-02 至 2021-12-31，OOS 为 2022-01-03 至 2025-12-31。全样本延续同一条组合路径，跨界保留已有份额与现金。切点沿用论文的 2021 年末，并延长后段研究区间。
- 以 NYSE 全日交易日历检查数据完整性，含常规节假日及 2018、2025 年两次全国哀悼日休市。提前收市仍计一个交易日。遇到缺场次或无效行情即中止。首次运行缓存 yfinance 原始返回表的 CSV 和 UTC 抓取时间，之后复用同一标的及日期对应的快照。[NYSE 节假日规则](https://www.nyse.com/publicdocs/nyse/markets/nyse/rule-filings/sec-approvals/2021/%28SR-NYSE-2021-56%29%2034-93183.pdf) · [2018 年休市](https://ir.theice.com/press/news-details/2018/New-York-Stock-Exchange-to-Honor-President-George-H-W-Bush/default.aspx) · [2025 年休市](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
- 用 `auto_adjust=False` 下载 Yahoo 已按拆股调整的 `Open`、`Close`，并取得分红和资本利得派发。信号收益按 `(当日收盘价 + 当日派发额) / 前收盘价 − 1` 计算。模拟用同一拆股口径的可分割份额，除息日派发归前一收盘持有的份额，并在除息日收盘时计入现金，可用于以后的调仓。[Yahoo 行情字段](https://finance.yahoo.com/quote/XLRE/history/)

## 成交与计量

- 每月最后一个交易日 `t` 收盘生成权重，默认在下一交易日 `t+1` 的开盘估值、定量和模拟成交。旧仓承担隔夜价格变化，新仓承担成交后的日内变化。使用当日开盘价和成交前现金求目标差额，先计算卖出净款，再将计划买入量按含费可用金额等比例缩减。闲置现金收益为零，余额始终非负。
- 默认每侧佣金 5 bp，滑点 5 bp。买入价为开盘价上浮滑点、卖出价为开盘价下调滑点，再按实际模拟成交金额扣佣金。基准使用相同规则。换手按每次买卖的开盘参考金额之和除以开盘成交前组合价值，在报告区间累加，包含首次建仓。交易笔数按发生净买卖的标的逐次合计。
- 按 252 个交易日年化。普通夏普以零收益为参照，超额夏普以扣除同日 BIL 日总收益的序列计算。模拟在评估首日开盘前持有现金，BIL 使用同一场次的收盘到收盘收益。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 6`，计入默认 Ward HRP、一组固定均值–方差基准和四组仅使用 IS 的 HRP 对照。对照包括 210 日和 294 日窗口、单链接、佣金与滑点各加倍。正式 `RESULTS_JSON` 使用预设的 252 日 Ward 规格，参数无需通过这些对照选择。

- **信号滞后。** 每个窗口截止于该次月末信号收盘，执行场次至少晚一个交易日。成交日收盘仅用于收盘估值及随后的信号窗口。
- **发布时间。** 价格信号只依赖上一场次或更早已结束的日线及对应除息信息。成交时使用开盘价、既有份额和此前现金。除息日派发在开盘后计入现金，BIL 只进入事后指标。没有宏观或财报数据输入。
- **拆股与复权。** Yahoo 的拆股口径在各资产内共同缩放历史价格和同口径派发额。信号依赖相邻期比率，开盘成交额度及组合估值在这种共同缩放下保持一致。成交不采用 `Adj Close` 或由当日收盘倒出的调整因子。
- **IS/OOS 隔离。** 稳健性函数只接收截至 IS 分界的行情切片。主规格和基准在两段都依当时已有历史滚动估计，OOS 行情不参与过去的估计或参数选择。

用缓存行情核对每次信号和执行场次。扰动首次成交日的收盘价和派发额后，开盘成交份额与剩余现金保持一致。对各标的分别按常数缩放价格和派发额后，主策略与基准的日结果在浮点容差内一致，并核对了实际拆股日的收益连续性。截去 OOS 行情后，两者的 IS 日结果逐项一致，完整路径的现金余额均非负。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 基金池来自样本前的公开名单，但固定资产池及基金家族为回顾性研究设定，结果依赖存续产品及今天可取得的历史数据。未重建逐时点的候选池、增删规则或退市与清算流程。行业定义和 ETF 底层成分会变化，美国行业组合只近似论文的印度主题分散问题。
- OOS 为回顾性切分。固定参数和回测代码缺少在后段行情出现前冻结的记录。只有一次切分，敏感性范围限于少量配置。相关性、波动率与预期收益会随市场状态变化，分散和风险估计可在压力期失效。均值–方差基准可能集中于少数行业。
- Yahoo 行情是事后抓取快照，缺少逐日的初次发布时间和历史修订版本，晚发布的更正及拆股、派发漏记或重记无法逐时点核对。总收益假设派发与价格采用相同份额口径。除息日收盘确认现金早于许多实际派息日，分红税和个别非现金重组未单独处理。
- 开盘价同时用于模拟定量和成交。模型假设可用碎股、同轮卖出净款可即时购买、滑点固定，忽略交割时间、市场冲击、流动性上限、税项、实际价差和拍卖排队。BIL 是含基金费用和价格波动的国库券代理。模拟闲置现金利率固定为零。
- 未重建印度 NSE 个股名单、原文训练期固定权重、随机有效前沿及自编码器。基准采用零参考利率，年化假设和样本均不同，结果不能直接与论文表格比较。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
