# 1100_decision_induced_ranking_explains_predic

研究状态为已回测，待审查。

## 论文与策略思路

*Decision-Induced Ranking Explains Prediction Inflation and Excessive Turnover in SPO-Based Portfolio Optimization*，Yi Wang、Takashi Hasuike，2026 年，CC BY 4.0。[候选条目所引论文](https://arxiv.org/abs/2605.01176) · [v4 全文](https://arxiv.org/html/2605.01176v4)

论文用 KKT 条件解释组合选择如何取决于风险和交易成本调整后的边际分数。作者在 DOW、ETF_A 和 ETF_B 三组资产上做月度回测，用 2019 年数据预热，在 2020–2026 年滚动训练线性 SPO+ 模型。每轮用九个月训练、三个月做贝叶斯超参数验证，比较预测截断、截面重缩放和部分调仓。两种分数变换都能控制数值范围，但对排序和分数间距的作用不同。论文将部分调仓发现限定在所测试的预测模型、成本与风险设定内。[论文 §2–6](https://arxiv.org/html/2605.01176v4)

本实现采用论文的 ETF_A（EEM、EFA、JPXN、SPY、XLK、VTI、AGG、DBC），按月执行多头均值–方差优化。预测一侧采用 C560 建议的先预测后优化思路，以 21、63、126、252 个交易日总收益和 63 日收益波动率作为特征。每个截面先去均值，再使用最近 12 个已结束的月度样本估计特征尺度和岭回归系数，固定惩罚系数为 10。标签为相邻两次计划成交的开盘到开盘总收益，在每个月的 ETF 截面去均值。岭回归共用各资产的系数。

正式配置用论文的 Clip+Adj。先将预测分数截断至 ±10%，然后用过去 220 个交易日总收益估计协方差，乘以 21 转到月度口径并加入对角正则项 \(10^{-6}\)。优化目标为预测收益减去方差惩罚和权重变动的 L1 惩罚，风险厌恶系数为 20，L1 系数为 50 bp。用信号日收盘后漂移的风险资产权重作为调整基准，只向求得的目标移动差距的 10%。首次由现金建等权组合。等权基准在同一 ETF_A 上按月再平衡，采用相同的成交与费用模型。

## 开源同类实现

按论文题名、作者和编号搜索 GitHub、PyPI、Zenodo、OSF，并检索教程、复现包及研究笔记本。检索式包括 `"2605.01176" Yi Wang Hasuike github code replication`、`SPO+ mean variance portfolio optimization oracle PyEPO`、`cvxportfolio ranking SPO transaction cost` 和 `QuantConnect Quantopian research notebook mean variance turnover`。论文专属官方代码和复现包均为 none found。

- SmartPredictThenOptimize（MIT）是原始 SPO+ 论文的配套实现。其 Julia/JuMP 组合求解器在方差上限和预算约束下最小化线性目标。本实现沿用预测与优化求解器之间清晰的接口，用 SciPy 求解包含方差与换手惩罚的目标，并用岭回归拟合标签。[项目](https://github.com/paulgrigas/SmartPredictThenOptimize) · [组合求解器](https://raw.githubusercontent.com/paulgrigas/SmartPredictThenOptimize/master/oracles/portfolio_oracle.jl)
- Cvxportfolio（GPL-3.0）的示例用当前权重构造交易变动，并对照排序策略和单期组合优化。其示例支持多空、杠杆和因子风险，本实现采用论文的多头 ETF、样本协方差、部分调仓与延迟开盘成交。示例里的 SPO 指单期优化。[项目](https://github.com/cvxgrp/cvxportfolio) · [Ranking and SPO 示例](https://www.cvxportfolio.com/en/1.3.1/examples/paper_examples/rank_and_spo.html) · [PyPI](https://pypi.org/project/cvxportfolio/)
- PyEPO（MIT）的示例用真实目标下的最优解与预测驱动的最优解训练 SPO+。它用于比对训练流程。本实现用历史开盘收益训练岭回归，并在预测后应用同类约束优化。[项目](https://github.com/khalil-research/PyEPO) · [PyPI](https://pypi.org/project/pyepo/)
- QuantConnect 稀疏跟踪教程是只读检索结果，页面未标明许可。它研究指数跟踪和稀疏持仓，与本策略的收益预测和部分调仓目标不同。[研究笔记本](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)

以上策略与模拟逻辑均独立编写。

## 数据、时间与成交

- 数据仅来自 Yahoo Finance 的美国上市 ETF 日线，经 yfinance 获取。抓取使用 `auto_adjust=False`、`actions=True` 和 `repair=False`。将 yfinance 原始返回表直接序列化为 CSV，在首行写入各文件的 UTC 抓取时间，并缓存至 `data_cache/`。输出的 `DATA_FETCHED_AT` 取本次所用快照中最新的时间。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance，Apache-2.0](https://github.com/ranaroussi/yfinance) · [日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 2017–2019 年为预热期，IS 为 2020–2022 年，OOS 为 2023–2025 年。回测覆盖 2020-01-02 至 2025-12-31，组合跨 IS/OOS 边界连续持有。OOS 按相同规则滚动更新系数。
- 信号在前一个交易日收盘后生成，默认在每月首个交易日的开盘模拟成交。使用当日开盘价和已有可用现金确定单位数，先卖后买，买入预算不足时按比例缩减。每笔买卖按开盘名义金额计提 50 bp 成本和 5 bp 滑点。现金无利息，采用可分割单位。
- 开盘与收盘使用 Yahoo 仅拆分统一后的价格。总收益特征、标签与 BIL 日收益用除息日记录的现金股息及资本利得分配计算。模拟中分配归上一收盘已持有的头寸，除息日计入应收款，从除息日起满 60 个日历日后的首个可用交易日转入可用现金。
- 每年按 252 个交易日折算。超额夏普使用策略日收益减去 BIL 日总收益的序列。换手按开盘买卖名义金额之和除以成交前可用组合价值并年化，成交笔数按有成交的 ETF 买卖分别计数。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。最后一行为默认规格的 `RESULTS_JSON`。

## 稳健性与前视自检

实际运行的参数组合数为 `PARAM_COMBOS_TRIED: 7`。六个备选仅使用 IS，分别把调仓比例改为 0.05 和 0.20，把风险厌恶改为 10 和 50，将 Clip 改为截面 Rescale，以及将 L1 换手惩罚、成交成本和滑点同时加倍。默认规格在运行前固定，稳健性结果仅作比较。

- 信号滞后与成交数量。信号和目标权重在成交日前确定，成交数量仅使用当日开盘价、持仓与可用现金。收盘价只用于当日估值和生成以后成交的信号。
- 数据可用时间。收益、波动率、协方差使用截至信号日收盘的数据，岭回归只使用退出开盘已发生的标签。期间分配按除息日进入收益，按上述延后规则进入可用现金。无宏观或财报数据。
- 拆分与价格调整。特征仅用同口径价格比率及收益波动率。拆分统一价格和组合单位使用同一尺度，分配单独计入，模型不读取 Yahoo 的 `Adj Close`。
- IS/OOS 分离。每次拟合从当时已完成的月份估计尺度和系数。IS 备选使用在分界前截断的预测数据。样本截断及扰动测试检查了已形成的早期预测和开盘交易是否受之后的行情影响。

## 已知缺陷与局限

- 无独立非作者审查
- 固定使用论文事后列出的 ETF_A。组合纳入的产品均有覆盖样本期的历史，样本存在基金筛选及幸存者偏差。SPY、VTI 与 XLK 等基金敞口重叠，样本无法代表股票全市场。没有历史指数成分数据，也未复现论文的 DOW、ETF_B 两组实验。
- IS/OOS 是历史上的回顾性分割。OOS 只代表固定规则在后续历史窗口的表现。滚动拟合只有少量相互相关的 ETF 月度标签，参数敏感性覆盖范围有限。
- 用固定惩罚的岭回归与简化特征替代原文的 SPO+ 端到端目标、原始特征、九个月训练加三个月贝叶斯调参，以及随机种子重复实验。基准改为同池等权月度再平衡。这里的设计无法检验 SPO+ 训练是否引发分数膨胀，也无法识别排序变化对换手的独立影响。[论文 v4](https://arxiv.org/html/2605.01176v4)
- 开盘价加固定成本是近似成交模型。没有整手、订单排队、成交量约束、市场冲击、开盘流动性和税费模型。隔夜价格变化及现金约束会让成交后的权重偏离信号目标。均值–方差优化对短窗协方差估计和相关性变化敏感。
- Yahoo 历史日线和公司行动可能修订，快照没有逐时版本。分配的实际到账日以固定 60 个日历日代替，无法覆盖特殊分配或延迟到账。预测标签假设除息日再投资，与实际模拟的应收款及闲置现金处理存在差别。BIL 总收益是短期国债代理，含基金自身的价格及追踪偏差。
