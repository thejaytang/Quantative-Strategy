# 629 · 跨资产 ETF 的 SGLD 尾部风险配置

已回测，待审。

## 思路与论文来源

用过去 252 个交易日的跨资产 ETF 日总回报构造联合损失情景，估计组合在最差约 5% 情景中的平均损失。每月以随机梯度朗之万动力学（SGLD）联合更新 VaR 阈值和资产权重的未归一化参数。Softmax 令权重为正且总和为 1。L2 惩罚作用于阈值和未归一化参数，抑制过大的参数值。目标只考虑尾部损失和正则项，因此即使历史风险较小也可能牺牲收益或集中配置于少数低波动资产。

Yan Ding, Sotirios Sabanis, Ying Zhang（2026）。*Non-asymptotic analysis of SGLD with discontinuous stochastic gradients: a new route to portfolio CVaR minimization*。[arXiv:2611.00578](https://arxiv.org/abs/2611.00578)

论文第 2 节给出带 L2 正则的正部损失、Softmax 和含高斯噪声的更新式。第 4 节以独立高斯资产损失做 3 只和 15 只资产的估计实验、30 至 160 只资产的维度实验，以及 10 只资产的优化器对照。维度实验用 100 条轨迹估计超额风险，并用高斯目标的一阶条件求参考解。该实验没有历史市场样本、调仓制度或成交成本。证明以独立同分布及有限矩等条件为基础，其收敛界衡量优化误差，历史样本的序列依赖和样本外表现需另行检验。[论文第 2–4 节](https://arxiv.org/html/2611.00578v1)

本实现采用第 4.3 节的 95% 置信水平、正则系数 `5e-5`、逆温度 `1e7` 和步长 `5e-4`。损失统一乘以 100，以百分点计。用历史窗口均匀有放回抽取 8 个完整跨资产日情景，并对同一小批量平均梯度。每月从零初始化，按固定日期种子运行 60,000 步，平均末 10,000 步的 Softmax 权重。小批量、有限步数和末段平均是本文采用的工程设置。联合抽样保留日内资产间的相关性，时间顺序仅用于滚动截窗。Wasserstein-2 收敛证明及高斯模拟的维度实验不在本回测范围内。

## 开源同类实现

- 论文官方代码或独立复现包 `none found`。检索了 arXiv 正文和条目，并用 `"2611.00578" "github" code Ding SGLD CVaR replication`、`"portfolio" "SGLD" "CVaR" site:github.com`、`QuantConnect Quantopian CVaR portfolio optimization notebook` 及 `PyPI PyPortfolioOpt EfficientCVaR` 查询 GitHub、复现包、教程、研究笔记本和 PyPI。
- PyPortfolioOpt `EfficientCVaR`（MIT）用逐情景松弛变量实现 Rockafellar–Uryasev 经验目标，提供了符号方向、尾部概率分母和权重预算的交叉核对。此处采用论文中的 Softmax 和 SGLD，按月估计并用开盘价模拟成交。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- TensorFlow Probability 的 SGLD（Apache-2.0）展示了如何将梯度漂移与高斯扩散写进同一步更新。该项目用 RMSProp 预条件及后验采样约定。此处直接用论文式（8）的标量步长、各向同性噪声和式（9）的人工梯度。[源码和许可](https://github.com/tensorflow/probability/blob/main/tensorflow_probability/python/optimizer/sgld.py)

以上实现用于方法对照，策略代码独立编写。

## 数据、样本与执行

- 免费公开数据来自 yfinance。资产池为 SPY、EFA、EEM（股票），IEF、TLT、LQD、TIP（债券），GLD、VNQ、DBC（黄金、房地产和商品）。BIL 用于计算超额夏普。美元计价，基准为同池等权，采用相同调仓日和成交摩擦。
- 数据从 2008-01-02 起用于预热。回测为 2010-01-04 至 2025-12-31。样本内截至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，两段连续持仓。固定资产池要求各 ETF 有完整起始历史。按今天仍存续的基金回看存在生存偏差，资产池选择也可能有事后选择偏差。
- 月末以当日收盘为最后一条输入，下一交易日开盘成交。换仓金额取决于开盘标记的旧仓和目标权重，求解扣费后可投入金额。所有买卖分别计每边 2 bps 手续费和 3 bps 滑点，按成交金额合计扣减。使用税前、分数份额的总回报模型，现金不计息、始终非负，无杠杆。
- 使用 Yahoo 的拆分调整开盘价和收盘价（`auto_adjust=False`），结合除息日股息与资本利得分配。除息前参考价为上一收盘减当日分配，隔夜按当日开盘相对该参考价计，盘中按开盘到收盘计。这是税前总回报复投约定。信号和成交金额使用相邻价格比值和开盘价计算，后续拆分对既往相对价格中的共同缩放会抵消。现金分配只在除息日及之后进入序列。Yahoo 历史数据会修订。[yfinance 行情字段](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [Yahoo 复权因子说明](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)
- 夏普按 252 日年化。`sharpe_excess` 使用同期组合减 BIL 的日收益及其波动。年化换手为日度买卖金额合计除以交易前开盘组合价值的均值乘 252，计入初次买入。`n_trades` 每次超过开盘组合价值 `1e-10` 的 ETF 买卖各计一笔，期末不强制清算。

## 前瞻自查与稳健性

- 默认在信号收盘后的下一个交易日开盘成交。调仓前用旧仓承担隔夜回报，目标权重只承担成交后的开盘到收盘回报。成交日收盘仅用于事后估值。按每月首个交易日识别上月最后一个收盘。
- 只用已结束交易日的市场数据生成信号。输入只有市场价格与除息日分配。基金分配作为除息日总回报的一部分，例如 iShares 的分配安排在除息日前一个交易日盘后公布。BIL 同期收益仅用于指标。价格与分配统一采用拆分调整口径，历史窗无后续数据归一化。[iShares 分配时间表](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- 参数在查看结果前固定。每个滚动窗独立重估，样本外持仓延续样本内期末状态。敏感性仅在样本内运行，默认参数生成 `RESULTS_JSON`。
- `PARAM_COMBOS_TRIED: 6`。一套正式配置、231 和 273 日窗、94% 和 96% 置信度、双倍手续费与滑点，每次只改一个维度或一组共同倍增的交易摩擦。同池等权是预设基准。
- 自查中改动成交日收盘及后续收盘，确认开盘目标、成交和既有样本内信号保持一致。另检查除息日分配对更早日期的隔离、拆分单位缩放、旧仓和新仓的隔夜与盘中收益归属，以及开盘交易扣费后的资金约束。

## 风险

一年窗口仅有约 13 个尾部交易日，缺少危机情景时尾部风险可能被低估。历史联合损失分布会随资产相关性和政策环境改变。有限 SGLD 步数、温度和正则会影响权重，可能集中于少数资产。模拟以日线开盘价和固定基点近似执行，忽略盘口深度、冲击、税费及分配到账时差。数据供应商的回溯修订与资产池生存偏差也可能影响结果。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。行情缓存位于 `./data_cache/`，运行时会显示抓取时间、价格口径、样本内敏感性、正式分段指标及基准。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
