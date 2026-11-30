# 665 动态均值–方差资产配置

研究用途。JOB-20261125-quant-strategy-burn 新增，已回测，待 Gatekeeper 审查。

## 论文与研究思路

- 标题：Dynamic Mean-Variance Asset Allocation in General Incomplete Markets A Nonlocal BSDE-based Feedback Control Approach
- 作者：Qian Lei, Chi Seng Pun, Jingxiang Tang
- 年份：2024
- 原文：[arXiv:2412.18498](https://arxiv.org/abs/2412.18498)

论文在不完全市场中把时间不一致的均值–方差目标视为各期投资者之间的博弈。均衡头寸分为短视需求与跨期对冲需求，分别联系到第二类线性 Volterra 积分方程和非局部倒向随机微分方程（BSDE）。第 3.2 节的 Remark 2 给出只含终值目标时的修正漂移和条件期望表示。第 3.4 节用 CKLS 扩散驱动股票的随机波动率。第 4 节用 Laguerre 多项式、最小二乘回归和 Picard 迭代实现向后 Euler 求解，用模拟 CIR 和 OU 路径与解析解比较，并用模拟 CKLS 路径考察扩散指数错设和折现变化。部分实验用 10,000 条模拟轨迹，未设真实资产的历史样本或样本外期。论文的结论受模型和矩条件约束，作者也把离散时间、多资产及随机利率列为进一步研究方向。[论文正文](https://arxiv.org/html/2412.18498v1)

## 开源同类实现

- [pymle（MIT）](https://github.com/jkirkby3/pymle) 的 [CKLS 模型](https://github.com/jkirkby3/pymle/blob/master/pymle/models/CKLS.py)、[转移密度](https://github.com/jkirkby3/pymle/blob/master/pymle/core/TransitionDensity.py) 与 [利率拟合示例](https://github.com/jkirkby3/pymle/blob/master/examples/RealDataExample_CKLS_Fit_Interest.py) 展示了状态依赖扩散和离散准似然的实现思路。示例对 10 年期利率降采样并比较 Kessler 与 Shoji–Ozaki 近似。本研究用短端利率、固定扩散指数与滚动日频 Euler 加权回归，另行估计 ETF 与利率创新的协方差。
- [PyPortfolioOpt（MIT）](https://github.com/PyPortfolio/PyPortfolioOpt) 的 [PyPI 页面](https://pypi.org/project/pyportfolioopt/)、[二次效用优化](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) 和 [协方差收缩](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) 提供了有界配置和收缩估计的参考。本研究收缩 ETF 回归残差的非对角协方差，允许把剩余权重配置给 BIL，并将利率对冲加入目标函数。
- [QuantConnect 均值–方差研究笔记本（Apache-2.0）](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb) 演示了长仓约束下的单窗口有效前沿与 SLSQP。本研究在每个信号日前滚动估计，模拟次日开盘及交易摩擦。
- 用 `2412.18498 GitHub replication`、`Dynamic Mean-Variance Asset Allocation in General Incomplete Markets supplementary code` 和 `CKLS intertemporal hedging Python` 搜索了论文、作者主页、GitHub 和复制资料库。论文专用代码为 none found。上述项目只提供方法参考，策略代码独立编写。[作者出版物列表](https://personal.ntu.edu.sg/cspun/research.html) [正式发表页](https://epubs.siam.org/doi/10.1137/25M1808210)

## 策略实现

将短端利率作为影响投资机会的状态变量。每月使用最近 504 个交易日估计 CKLS 的均值回复和状态依赖扩散，以 BIL 为资金基准，用岭回归估计各 ETF 的条件超额收益，并估计收益残差的收缩协方差及其与利率创新的协方差。基准指数 `p=0.50` 取自论文的 CIR 特例，风险厌恶系数 4 取自论文的终值模拟例，其他历史 ETF 回测参数预先写入配置。

采用论文第 3.2 节终值特例的多资产离散近似。先在一维利率网格上用高斯求积向后递推未来 63 个交易日的预期配置机会，递推的日收益项为 `μᵀΣ⁻¹μ/γ`，利率状态漂移扣除 `cᵀΣ⁻¹μ`。其中 `μ` 为条件超额收益，`Σ` 为收益残差协方差，`c` 为收益与当期利率冲击的协方差向量。再用机会价值对利率的梯度 `V′` 把短视收益项调整为 `μ − γcV′`，求解一次长仓二次优化。风险 ETF 单只权重上限为 65%，总权重不超过 100%，剩余配给 BIL。终值近似省去运行目标、Volterra 方程及完整的非局部 BSDE，递推采用无约束解析项，长仓与集中度限制在最终配置时实施。

## 数据、样本与执行

- 数据来自 yfinance 的 Yahoo Finance 日线及分配事件，无需密钥。风险资产为 SPY、EFA、IEF、TLT、LQD、GLD，BIL 为短债 ETF，`^IRX` 为 13 周美国国库券收益率市场报价。利率使用百分值转小数后加固定 25 bps，供正状态扩散拟合。使用市场报价以避开宏观序列修订，利率缺失日跳过相关拟合区间。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.history.html) [Yahoo Finance 利率历史数据](https://finance.yahoo.com/quote/%5EIRX/history/)
- 数据预热自 2007-07-01 开始。回测为 2010-01-04 至 2025-12-31。样本内截止 2017-12-31，样本外自 2018-01-01 起按交易日计算，沿用边界前的持仓及窗口。论文于 2024 年发布，因此样本外为历史滚动检验。基准为每月恢复至 60% SPY、40% IEF 的组合，采用相同的执行与费用。
- 月末最后一个交易日收盘后形成目标。下一交易日开盘按当时开盘价、旧头寸和现金计算数量，先卖后买，预留手续费和滑点。单边手续费 2 bps，滑点 3 bps，均从成交名义额扣除。初始为现金，可持有小数份额。再平衡时每笔 ETF 买入或卖出计一笔，换手为双边成交额除以当日开盘交易前组合价值后按年汇总。
- 价格使用 yfinance `auto_adjust=False` 的 Yahoo 拆分调整开收盘价，并用当日除权的现金分配在开盘等价再投资。组合与模型使用相同的总回报口径，BIL 收益用于计算超额夏普。除权开盘再投资近似忽略派息到账等待、税务和零碎份额限制。

## 前视自查与稳健性

1. 信号与成交。月末信号与下一交易日开盘之间至少间隔一个交易日。开盘成交数量与扣费只用开盘可知信息，当天收盘价用于盘后估值。
2. 数据可得性。每次信号把 `^IRX` 截止日再向前移一个交易日，联合拟合的 ETF 收益也截止该日。利率缺值不回填，模型采用已结束的交易区间。
3. 拆分与分配。使用同一拆分口径的开收盘价，不重复应用拆分事件。固定份额尺度在收益率和成交权重中抵消。分红及资本利得分配仅在各自除权日进入前一日已持有的份额，计算成交数量时不使用 Yahoo 的后复权收盘价。
4. 样本内外。默认参数固定，所有拟合为向后滚动。稳健性只运行样本内，样本外沿用默认参数和样本内末期头寸。

核对时扰动了成交日收盘价及利率截止日之后的观测，目标权重与开盘成交数量一致。仅传入样本内数据重跑所得的每日结果也与完整回测的样本内区间一致，并检查了 BIL 反向拆分日及开盘费用和现金约束。

`PARAM_COMBOS_TRIED: 7`。默认组合计一次，样本内逐项改变 CKLS 指数至 0.35 和 0.65、对冲期限至 42 和 84 个交易日，并检查关闭对冲及手续费与滑点同时翻倍。固定权重基准只用于比较。

## 风险

ETF 名单根据今天已知且仍存续的基金固定，存在品种选择和存续偏差。单一短端利率难以捕捉期限结构、信用和股票风险的变化，CKLS 在低利率、政策跳变或报价停滞时可能失配。短样本使条件均值、利率冲击协方差和对冲梯度易受估计误差影响。Yahoo 历史记录可能出现更正。次日开盘的实际可成交规模和摩擦可能与模拟不同。

在本目录运行，历史数据下载时间写入 `data_cache/` 中的行情快照，运行结果输出到标准输出。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
