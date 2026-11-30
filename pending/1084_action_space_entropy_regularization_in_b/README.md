# 1084_ action_space_entropy_regularization_in_b

## 研究思路与来源

原论文为 Andy Au (2026), *Action-Space Entropy Regularization in Bayesian Markowitz*。阅读 arXiv v4 全文，许可为 CC BY-SA 4.0。[论文条目](https://arxiv.org/abs/2602.16862) · [v4 全文](https://arxiv.org/html/2602.16862v4)

原文构建了一个有限期限的连续时间模型，包含一种风险资产和一种无风险资产。风险资产的波动率已知，漂移恒定但未知，标准化超额漂移服从高斯先验。投资者根据价格观测更新后验，再通过 HJB 方程求出最优动作分布。由于价格观测独立于投资者的持仓，动作空间的 Shannon 熵仅改变高斯动作的方差，均值控制与确定性贝叶斯 Markowitz 反馈一致。闭式随机策略的可容许性要求初始后验方差与期限的乘积小于 7/2。原文第 6.5 节只展示了模型参数下的动作方差曲面，未使用历史行情，也没有实证样本日期或可直接移植的回测参数。[v4 全文](https://arxiv.org/html/2602.16862v4)

本策略将确定性均值控制的思路应用于多行业 ETF。每月用最近 189 个交易日的总收益估计漂移及协方差。协方差按 15% 向自身对角线收缩，预期收益按 Bayes–Stein 强度向全局最小方差组合的均值收缩，再用后验预测协方差计入均值估计的不确定性。优化器求解均值–方差效用，风险厌恶系数为 4，目标权重之和为 100%，单一 ETF 目标上限为 30%。优化目标按 21 个交易日折算换手惩罚，参照信号日收盘的实际权重。其余输入来自配置，参数为本研究预先设定的离散化选择。Bayes–Stein 估计源自 Philippe Jorion (1986)，论文版权归华盛顿大学。[Bayes-Stein Estimation for Portfolio Analysis](https://doi.org/10.2307/2331042)

## 开源同类实现

论文官方页面、GitHub、PyPI、教程和 QuantConnect／Quantopian 风格笔记本中，原文直接复现为 none found。检索词包括 `"Action-Space Entropy Regularization in Bayesian Markowitz" "2602.16862" GitHub replication code`、`"Bayes-Stein" portfolio Jorion tutorial replication notebook Riskfolio skfolio` 和 `site:quantconnect.com OR site:quantopian.com "Bayes-Stein" mean variance portfolio`。

- **skfolio `ShrunkMu`，BSD-3-Clause。** 阅读了 `BAYES_STEIN` 的收缩系数、可选的最小方差均值目标和协方差接口。本实现独立编写，用线性方程求解代替显式求逆，并加入特定的对角线协方差收缩与预测协方差修正。[源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/expected_returns/_shrunk_mu.py) · [文档](https://skfolio.org/generated/skfolio.moments.ShrunkMu.html) · [PyPI](https://pypi.org/project/skfolio/)
- **Riskfolio-Lib `mean_vector`，BSD-3-Clause。** 阅读了 `BS` 与 `b2` 目标的实现并对照其均值–风险教程。用它核对了按横截面分散度自适应地选择收缩强度的公式。权重约束、换手惩罚及逐日开盘撮合按本研究的执行设定实现。两套开源参考提供的是截面估计器，Au 的连续时间动作分布来自论文的理论推导。[源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ParamsEstimation.py) · [教程目录](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md) · [PyPI](https://pypi.org/project/riskfolio-lib/)

## 数据与执行

- 免费日线来自 Yahoo Finance，通过 yfinance（Apache-2.0）读取。研究资产池为九只早期标普行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。基准按相同日历、成本与撮合规则月度等权再平衡。`sharpe_excess` 使用 BIL 含分配日收益作为参照。原始 yfinance 下载表的全部行和字段序列化为 CSV，存入 `data_cache/`，首行记录 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 行情从 2008-01-02 开始预热。配置回测日期为 2010-01-01 至 2025-12-31，实际交易日区间为 2010-01-04 至 2025-12-31。样本内截至 2017-12-31，样本外为 2018-01-01 至 2025-12-31。样本外接续前一交易日的仓位、现金与模型窗口。
- 每月首个交易日开盘再平衡，信号只读上一交易日收盘及此前数据。`lag_sessions` 可延长该间隔。成交金额以成交日开盘价标记旧仓并分配现金，单边按成交额计 5 个基点成本和 5 个基点滑点。撮合先为费用预留资金，并检查现金非负。按成交腿计数，换手是买卖成交额之和除以开盘组合价值再年化。
- yfinance 设置 `auto_adjust=False`，使用 Yahoo 拆股复权的 `Open` 和 `Close`。信号收益以同一拆股口径计入当日每份股息与资本利得分配。分配归属跨过除息日开盘的旧份额，并在该日收盘入账，因而下一交易日开盘起可用。回测使用同一拆股口径下的相邻价格比，检查报告的拆股事件是否有价格断点。

## 样本内稳健性与时间对齐自查

- `PARAM_COMBOS_TRIED: 6`。正式规格、两个相邻回看窗口（168、210 个交易日）、两个相邻风险厌恶系数（3、5），以及成本和滑点同时翻倍。五组替代规格只运行样本内，正式结果使用配置的默认规格。
- **信号与可用时间。** 每笔模拟成交均检查信号至成交的交易日间隔。收益窗口止于信号日收盘，除息日事件自该日收盘进入收益和现金，撮合的定量输入限于开盘价、既有仓位、当时可用现金及滞后目标。
- **拆股与样本边界。** 使用同口径相邻价格比并检查拆股日期的价格连续性。逐日比较完整回测的样本内前缀与只传入样本内行情的独立运行，要求结果完全一致。稳健性规格也只读取截至样本内末日的行情。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本输出正式样本内、样本外、全期和等权基准统计，最后一行是 `RESULTS_JSON`。状态为已回测，待审查。

## 已知缺陷与局限

- 无独立非作者审查
- 固定使用现在仍有报价的九只早期行业 ETF，存在事后筛选与生存者偏差。未按历史可投资标的重建资产池，也未纳入后来独立上市的房地产和通信服务行业基金。行业定义及 ETF 的内部成分曾变化。
- 日期切分为事后历史切分，样本外是模拟样本外。参数敏感性仅提供有限的样本内检验。滚动漂移和协方差仍会受估计误差、资产相关性突变及市场状态变化影响。
- 成交使用日线开盘价和固定比例费用，允许分数份额。模型忽略订单深度、分批成交、冲击随订单大小变化、税费和现金利息。分配于除息日收盘计入现金，实际支付日较晚时会高估可用资金。BIL 含有自身的费用、久期和市场波动。
- Yahoo 的历史价格、拆股、分配和交易日日历可能存在追溯修订与缺失。运行使用当前下载快照，缺少当时可见的数据版本。共同缺失的交易日可能无法仅靠逐标的对齐发现。拆股口径检查可发现明显断点，依赖数据源正确记录公司行动。
- 实证部分是对原论文确定性控制思想的离散化应用。以多资产滚动经验贝叶斯和带约束的单期效用优化替代原文的单资产连续时间滤波、HJB、终值目标反馈与高斯随机动作。回测结果不能检验原文的动作方差性质、随机策略可容许性阈值或熵项对学习无效的理论结论。[v4 全文](https://arxiv.org/html/2602.16862v4)
