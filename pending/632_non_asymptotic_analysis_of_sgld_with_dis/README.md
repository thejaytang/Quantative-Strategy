# 632 · 动态协方差过滤的跨资产 SGLD-CVaR 配置

已回测，待审。

## 思路与论文来源

Yan Ding, Sotirios Sabanis, Ying Zhang（2026）。*Non-asymptotic analysis of SGLD with discontinuous stochastic gradients: a new route to portfolio CVaR minimization*。[arXiv:2611.00578](https://arxiv.org/abs/2611.00578)

论文第 2 节用 Softmax 参数化多头权重，将 VaR 阈值与权重参数联合放入带 L2 正则的 CVaR 正部损失目标，并以带高斯噪声的随机梯度朗之万动力学（SGLD）求解。第 4 节使用独立高斯资产损失。作者以 3 只和 15 只模拟资产检验配置与尾部风险估计，以 30 至 160 只模拟资产研究维数对优化误差的影响，并用 10 只模拟资产比较 SGLD、tSGHMC 和两种近端随机方法。论文实验的参考解来自高斯目标的确定性优化，实验范围是数值精度与计算开销。理论界以独立同分布和有限矩等假设为基础。真实 ETF 损失存在时间依赖，界中的优化误差与样本外损失预测误差含义不同。[论文第 2–4 节](https://arxiv.org/pdf/2611.00578)

本策略每月用最近 252 个交易日构造联合损失情景。先用每个历史日之前可得的协方差对当天收益向量白化，再用信号收盘更新后的协方差重新缩放和相关化这些联合冲击，使历史尾部样本反映当时估计的波动和资产相关性。协方差采用零均值 EWMA，前 60 个日收益仅用于初始化，半衰期为 20 个交易日。求矩阵平方根前向对角矩阵收缩 20%，并对极小特征值设数值下限。两次变换均使用对称平方根。份额仅在月度成交日变动，市值权重随市场漂移。该协方差过滤是对同论文策略 629 的扩展，629 直接抽取未经协方差过滤的历史损失。

优化保留论文式 (6)–(9) 的联合目标、正部梯度、Softmax 和各向同性高斯噪声，并采用第 4.3 节的置信水平 95%、L2 系数 `5e-5`、逆温度 `1e7` 和步长 `5e-4`。损失用百分点表示。每次从等权参数和窗内等权损失的经验 VaR 初始化，以固定日期种子从窗内均匀有放回抽取 8 个完整跨资产情景。每月运行 40,000 步，取最后 8,000 次更新前的 Softmax 权重均值。有限迭代、小批量和迭代平均是工程选择。本研究范围为滚动 ETF 配置，高斯实验与收敛证明见原文。

## 开源同类实现

- 论文官方代码和独立复现包 `none found`。查阅 arXiv 条目、正文及关联代码栏，并以 `"2611.00578" SGLD CVaR code github Ding Sabanis Zhang implementation replication`、`SGLD CVaR portfolio GitHub Langevin`、`QuantConnect Quantopian CVaR portfolio optimization notebook`、`PyPI PyPortfolioOpt EfficientCVaR` 和 `multivariate filtered historical simulation covariance whitening GitHub` 检索官方代码、GitHub、复现包、教程、研究笔记本和 PyPI。
- PyPortfolioOpt `EfficientCVaR`（MIT）用逐情景松弛变量写出经验 CVaR，参照其损失符号、尾部概率分母和多头预算。本策略用论文的 Softmax 与 SGLD 联合更新阈值和权重参数，并用月度走步方式评估。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- QuantProjects（MIT）先用滞后的单变量 EWMA 方差标准化历史收益，再以一步方差预测缩放经验尾部风险。参考了方差与观测的时间对齐。本策略在资产层面用完整协方差矩阵和同步残差构造情景，再求组合权重。[方差源码](https://github.com/shahmeerkhurram/QuantProjects/blob/main/src/risk_engine/volatility.py) · [条件 VaR 源码](https://github.com/shahmeerkhurram/QuantProjects/blob/main/src/risk_engine/var.py) · [许可](https://github.com/shahmeerkhurram/QuantProjects/blob/main/LICENSE)
- Risk Hub 教程说明了按整行抽样与相关性缩放的区别。这里保留联合抽样，用收缩 EWMA 协方差一次性变换日情景，随后用 SGLD 做组合配置。[教程](https://riskhub.org/python-labs/filtered-historical-simulation-var)

以上资料用于方法对照，策略代码独立编写。

## 数据、样本与执行

- yfinance 提供免费公开的美元日线。样本涵盖股票（SPY、EFA、EEM）、债券（IEF、TLT、LQD、TIP）、黄金（GLD）、房地产（VNQ）和商品（DBC）。BIL 的同期日总收益用于超额夏普。基准为同池等权，使用相同调仓日期、现金分配处理和费用假设。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情从 2008-01-02 开始预热，评估从 2010-01-04 至 2025-12-31。样本内截至 2019-12-31，样本外从 2020-01-02 起，仓位跨分界日连续。资产池由目前仍存续且有完整历史的 ETF 构成，具有生存偏差与事后选池风险。
- 月末收盘形成信号，默认滞后一个交易日，于次交易日开盘成交。按当天开盘价和可用资金确定分数份额，买卖各按成交额计 2 bps 手续费及 3 bps 滑点。由可用资金同时承担目标仓位和摩擦，保持现金非负。现金零利息，无杠杆，期末保留仓位。
- yfinance 设为 `auto_adjust=False`，使用拆分调整后的开收盘价和同口径的现金分配。信号日总收益为当日收盘价加当日每份分配，再除以上一收盘价减一。模拟按除息日开盘前的份额确认股息和资本利得应收款，统一在 30 个日历日后首个交易日开盘前释放为可用现金。这一假定近似实际支付时间。回测按拆分调整份额计价，收益、成交金额与拆分造成的共同单位缩放无关。
- 指标按 252 个交易日年化。超额夏普使用日收益减同期 BIL 总收益后的序列。年化换手按各日买卖绝对成交额合计除以开盘总价值，再取日均值年化。初次买入计入换手，超过开盘总价值 `1e-10` 的单只 ETF 买卖各计一笔。输出另列 95% 日度经验尾部损失。

## 前瞻自查与稳健性

- **信号与成交。** 历史情景和协方差截至信号日收盘。成交日前一晚的市场变动由旧仓承受，开盘确定成交份额，收盘价仅用于成交后估值。异常或缺失行情会使程序报错，价格和信号均无向后填充。
- **数据可得性。** 输入为已收盘交易日的日线和当天生效的现金分配，无财务报表或宏观发布时点。除息日前的情景与可用资金均不包含该事件，除息日应收款仍受到账延迟约束。BIL 仅用于同期表现比较。Yahoo 历史快照可能有供应商修订。
- **拆分与复权。** 收益和成交在同一拆分调整口径下计算。信号只使用相邻日价格和当天生效的分配，份额和价格采用相反的拆分单位变化，抵消共同缩放。程序以显式现金流建模分配，从同口径价格形成开盘成交金额。
- **样本划分。** 正式规格在运行前固定。每月按当时数据重估，样本外自然滚动并延续样本内仓位。仅在样本内比较 16 和 24 日半衰期、直接使用未过滤联合损失、手续费及滑点同时加倍。正式 `RESULTS_JSON` 始终使用默认配置。`PARAM_COMBOS_TRIED: 5`，包括正式规格和四项对照。同池等权为预设基准。

在样本分界附近修改成交日及以后收盘价、增加一笔除息日分配、重标度一只 ETF 的历史价格和分配，并独立用样本内前缀生成信号。分别核对了开盘成交份额、分配到账前后的资金约束、拆分口径下的收益，以及样本内信号的一致性。

## 风险与复现

一年窗口包含的尾部观测有限，标准化冲击仍可能随市场状态变化。EWMA 在突发冲击时有滞后，协方差收缩可能低估某些共振，优化器也可能集中配置低波动资产。最小化尾部损失可能牺牲收益。成交模拟受日线开盘价、固定滑点、分数份额和统一分配到账延迟假设影响，并忽略税负、盘口深度与市场冲击。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次运行下载行情至 `./data_cache/`。输出包含原始抓取时间、价格口径、样本内稳健性、正式分段指标及基准。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
