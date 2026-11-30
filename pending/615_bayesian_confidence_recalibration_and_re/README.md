# 615_ bayesian_confidence_recalibration_and_re

## 论文与研究思路

**Bayesian Confidence Recalibration and Research-Equilibrium Criticality: Temporal Support in Robust Portfolios**  
Han Yanç（2026）  
https://arxiv.org/abs/2609.03741

论文第 2 节证明，共享高斯似然逐一更新先验时，备选漂移均值与基准均值之差在自然坐标中保持不变。以当期后验重新构造固定置信水平的区间，会改变对应的自然坐标集合。第 3 节在连续时间 CARA 框架中推导最坏情形配置及重标定的福利损失。电子附录 E.12 的标量例子及式 (185)、(202) 对照了重标定和继承规则，预测方差包含漂移估计误差。原文使用解析模型与参数化算例，无市场数据集、实证样本区间或可沿用的交易规则。动态结果依赖局部正则性和可行性条件，释放时滞的乘数界要求所考虑的时序分布处于次临界区间。

本研究将单步配置扩展到九个行业 ETF。每个季度最后一个交易日收盘，取最近 252 个交易日各行业相对 BIL 的日超额收益建立模型版本。样本协方差向自身对角阵收缩 20%。经验贝叶斯先验的共同均值由广义最小二乘估计，先验方差由行业样本均值的离散度扣除抽样噪声后估计，先验精度上限相当于 126 个观测日。季度内固定先验和似然协方差，每月并入版本建立后新增的日超额收益。若累计有效观测数为 $N$，后验漂移协方差为 $V=\Sigma/N$。

主策略每月将后验均值的各坐标上下各扩展 $z\sqrt{V_{ii}}$，其中 $z=1$ 沿用论文标量示例的尺度。多头权重的最坏漂移位于矩形的下界。优化目标用该下界计算预期日超额收益，用 $\Sigma+21V$ 衡量 21 日累计超额收益的预测方差除以 21，再按年化尺度施加风险厌恶系数 5，并扣除 $0.02\lVert w-w_{\mathrm{prev}}\rVert^2/2$ 的权重变动惩罚。$w_{\mathrm{prev}}$ 取信号日收盘时的实际行业权重。行业权重非负、总和至多为 1，余额配置 BIL。预测期、协方差收缩、先验上限、风险厌恶和权重罚项均为固定的离散模型设定。

继承对照保留季度版本建立时的自然坐标集合。因季度内 $V$ 与初始 $V_0$ 成比例，继承区间的漂移半宽等于初始半宽乘 $N_0/N$，重标定区间的半宽随 $1/\sqrt{N}$ 变化。两者沿用同一后验更新、风险模型和成交规则。实验范围限于单步多资产配置，省略连续时间续值及其对冲项、内生研发供给、因果网络乘数和动态重标定税。协方差在每个版本内作为给定的正则化估计。

## 开源同类实现

作者官方代码与同论文复现包均未找到。检索了论文 arXiv 正文、GitHub、PyPI、QuantConnect Research 笔记本及教程索引，使用的检索词包括 “2609.03741 Han Yanç code replication GitHub”、“Bayesian Confidence Recalibration Temporal Support replication notebook”、“Bayes Stein shrinkage skfolio” 和 “Riskfolio-Lib wc_optimization box uncertainty”。

- skfolio（BSD-3-Clause）。阅读了 ShrunkMu.fit 的 Bayes–Stein 实现，参考用协方差几何把有噪声的漂移估计收缩到共同中心的思路。本研究使用先验方差矩估计和季度内共轭更新，进而构造论文所需的两种后验置信规则。代码独立编写。[源文件](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/expected_returns/_shrunk_mu.py) · [PyPI](https://pypi.org/project/skfolio/)
- Riskfolio-Lib（BSD-3-Clause）。阅读了 wc_optimization 的矩形均值最坏情形项。其绝对值惩罚在多头约束下可写成下界漂移。本研究用高斯后验生成半宽，用 SciPy 求解带权重平滑的二次目标，并按论文的条件模型给定市场协方差。代码独立编写。[源文件](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- QuantConnect Research 的均值方差教程以历史收益均值和协方差描绘有效前沿，提供了基础对照。这里自行实现逐月估计、后验置信集及开盘执行，未移植其代码、数据或结果。[官方笔记本](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb)

## 数据、样本和执行

- 公开美元日线经 yfinance 下载至 data_cache/，缓存头保存实际 UTC 抓取时间。行业池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。BIL 是短期美国国库券 ETF，用于计算信号输入的超额收益、承接剩余权重及衡量超额夏普。SPY 买入持有作市场基准。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 2008-01-01 起请求预热数据。正式评价为 2010-01-04 至 2025-12-31。样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。样本外延续已有头寸及后验状态。
- 每月最后一个交易日 $t$ 收盘后生成目标权重，默认在 $t+1$ 的开盘报价确定可分割的模拟份额并成交。原头寸承担隔夜变动，调仓后的头寸承担开盘至收盘的变动。初始从现金起步，SPY 在首个样本交易日开盘建仓。期末按收盘价计量。
- 每笔 ETF 买卖的单边费用为 5 bps，滑点为 5 bps，BIL 和 SPY 按相同费率计费。程序用开盘市值和买卖总额同时求解摩擦后的可投资金额，现金余额保持非负，微小舍入误差归零。费用和滑点随成交名义金额扣减。
- auto_adjust=True 的开盘价和收盘价包含拆股及分配调整，以复权份额模拟总回报。收益、波动率、夏普及换手按每年 252 个交易日年化。超额夏普使用组合日收益减 BIL 同日收益。换手以买卖总额除以成交前组合开盘价值计，交易笔数按发生买卖的 ETF 逐项统计。

## 稳健性与前视自查

共运行 4 个参数组合。除默认规格外，只在样本内检验置信宽度 $z=0.8$、$z=1.2$ 和季度内保留初始自然坐标集合的继承方案。正式输出始终使用 config.yaml 的默认重标定规格。SPY 基准使用固定规则。

- **信号和成交滞后**。估计窗口止于信号日收盘，成交次序由交易日索引向后移至少一个交易日。开盘定量仅用开盘价、此前的收盘估值和已确定的目标权重，成交日收盘价用于之后的市值计量。
- **发布时间**。信号取已结束的 ETF 日线。BIL 当日收盘收益至收盘后进入训练数据。模型没有外接财报、宏观或成分公告数据。在超额夏普中使用同日 BIL 收益属于事后度量。
- **拆股与复权**。成交和计量使用同一复权体系。未来公司行动对之前价格施加的逐标的常数倍缩放，在已发生区间的价格比率中抵消。分配调整按数据源的复权日口径反映。
- **样本隔离**。三个对照都只接收截至 IS 结束的行情。OOS 的后验按当时已知的数据滚动估计。IS 和 OOS 均为对论文公开前行情的历史模拟。

自查时改变首个成交日的收盘价，开盘定量保持一致。将一只 ETF 的样本内开盘和收盘历史同比例缩放后，样本内逐日结果一致。截断 OOS 后，默认规格的 IS 逐日记录保持一致。所有默认规格的开盘成交均通过现金和摩擦核对。

## 风险与局限

固定池由现在仍存续的早期行业 ETF 构成，有幸存者和资产选择偏差，也省略了后来设立的行业基金。行业分类及基金成分可能随时间变化。高斯条件模型忽略厚尾和波动率切换，季度内固定协方差可能滞后于风险变化。区间按各行业的边际标准差设定，联合覆盖率不作设定。BIL 有自身费用、价格波动和利率风险。Yahoo 快照可能被历史更正。复权份额隐含分配再投资，开盘同价定量与成交、可分割份额及固定摩擦均为模拟假设，无法反映竞价成交量、价差变化和市场冲击。

## 运行

在本目录执行：

    /workspace/investment-system/strategies/.venv/bin/python strategy.py

终端输出样本内对照、主策略和 SPY 指标，最后一行为 RESULTS_JSON。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
