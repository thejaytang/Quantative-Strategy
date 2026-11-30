# 619_mixing_law_uncertainty_in_multivariate_n

研究用途。每月估计美国股票行业 ETF 的联合收益分布。若历史窗口内有多个混合模型的预测表现难以区分，就在同一个多头组合方向上比较它们的累积前景价值（CPT），以最坏情形的价值决定股票风险敞口。其余资金配置到短期美国国库券 ETF BIL。

## 论文来源

Nuerxiati Abudurexiti（2026），*Mixing-Law Uncertainty in Multivariate Normal Mean-Variance Mixtures: Semi-parametric Estimation and Robust Cumulative-Prospect Decisions*。[arXiv 摘要页](https://arxiv.org/abs/2607.18813) · [原论文全文](https://arxiv.org/html/2607.18813v1)

原文用 Yahoo Finance 的复权收盘价，研究 2020-01-02 至 2026-06-01 的 30 只股票及四只股票的单变量序列。对数收益按时间分成 70% 训练和 30% 留出。作者比较六个参数混合族和网格非参数极大似然估计（NPMLE），按训练样本协方差的行列式识别混合尺度，再根据联合预测对数得分的配对区块自助法构造有限模糊集。最后，作者沿共同的均值—方差方向最大化各模型 CPT 值的下包络，并用区间分支定界给离散情景目标提供全局最优性证书。论文的留出样本同时用于筛选模型和描述配置结果，作者指出独立投资评估需要额外样本或滚动设计，并应计入换手及成本。[原文第 2–7 节](https://arxiv.org/html/2607.18813v1#S5)

## 开源同类实现

- **原论文复现包**。正文的数据与代码可用性声明提到随稿附上复现文件。核查 arXiv 的 TeX 源包，里面只有文章源文件和图，附属文件路径返回 404。在 GitHub、Zenodo 和网页索引中用 `2607.18813 Abudurexiti code github zenodo reproducibility files`、`Mixing-Law Uncertainty Abudurexiti GitHub replication CPT NPMLE` 查找独立下载包，结果为 `none found`。以正文公式为依据独立实现。[TeX 源包](https://arxiv.org/src/2607.18813v1)
- **CVX Group 的 cptopt**。阅读了 `cptopt/utility.py`、示例和均值—方差前沿优化器，参考了先排序情景再对累积概率加权，以及在低维可行域内评估 CPT 的思路。该项目使用指数效用、修整后的概率增量，并在单一经验分布上优化。本实现采用 Abudurexiti 的幂效用和原始概率增量，在多模型共同方向上搜索最坏情形。仓库未列出许可证，代码独立编写。[GitHub](https://github.com/cvxgrp/cptopt) · [配套论文](https://web.stanford.edu/~boyd/papers/cpt_opt.html)
- **mvem**。阅读了多元 variance-gamma 模块，参考了以单一 Gamma 潜变量连接联合密度与偏度载荷的建模方式。该模块通过广义双曲族求似然和 EM。本实现以对数尺度求积实现联合密度及 EM，并自行实现时序验证和 CPT。包元数据标注 WTFPL，仓库 `LICENSE.md` 为空，代码独立编写。[GitHub](https://github.com/krisskul/mvem) · [PyPI](https://pypi.org/project/mvem/) · [仓库所列教程入口](https://mvem.readthedocs.io/en/latest/index.html)
- **INFORMS Journal on Computing 的 CPT 复现包**。MIT 许可，说明文档展示用滚动历史收益生成 CPT 配置情景，目标求解器是交替方向乘子法。本实现使用滚动拟合的条件正态混合情景和标量搜索，未采用其代码、数据或收益。[复现仓库](https://github.com/INFORMSJoC/2023.0243)
- **平台研究笔记**。以 `QuantConnect Quantopian cumulative prospect theory portfolio optimization` 检索，同一方法的实现为 `none found`。QuantConnect 的相关例子用历史曲线按月走步优化 Sortino，Quantopian 的协方差笔记讨论均值—方差配置的估计误差。仅作设计对照，本文采用自身的前向窗口、对角收缩和 CPT 目标。[QuantConnect](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/) · [Quantopian 笔记镜像](https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook)

## 研究实现

1. 以最近 252 个交易日的简单总回报拟合多元正态均值—方差混合。保留 Gamma（variance-gamma）、逆 Gamma（偏斜 Student-t）和对数正态三个混合族，每个模型都拟合自己的位置、偏度向量和条件协方差。用 EM 和对数尺度有限求积，连续混合尺度按均值为 1 参数化。省略原论文的行列式约束及网格 NPMLE。
2. 每个窗口前 80% 用于估计、后 20% 用于联合对数得分。用 5 日循环区块、1,000 次配对重抽样和 95% 区间筛选与领先模型的得分差无法区分于零的混合族。筛选后只用截至信号日的完整滚动窗口重估入选模型。
3. 用完整滚动窗口的均值和向对角收缩 10% 的协方差估计多头切点组合方向。若没有资产的样本均值超过模型现金利率，则目标为 BIL。沿同一方向，将股票权重总和限制在 0–100%。混合模型共享 Sobol 点，排序后压缩成 1,024 个等权分位情景。对风险权重网格及候选局部峰值求下包络的近似最大值。原文的区间全局最优性证书省略。
4. CPT 沿用论文的得失曲率 0.88、损失厌恶 2.25 和得失概率扭曲 0.61／0.69。模型中的确定性现金利率为年化 1.25%，正式参考收益为论文示例之一的年化 5%。组合中实际低风险部分按 BIL 的价格和分配计值，超额 Sharpe 也以 BIL 总回报为基准。

## 数据、成交与时序自检

- **资产池和幸存者偏差**。固定使用 1998 年首批九只 Select Sector SPDR，XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV 和 XLY。该发行批次在回测开始前已经确定，行业基金持有各期指数成分。BIL 为储备资产，SPY 为开盘买入后持有的全样本基准。本研究仍受基金系列选择及行业指数规则变更影响。[公开披露的基金批次](https://www.sec.gov/Archives/edgar/data/312070/000110465917064654/a17-24640_32424b2.htm)
- **数据和可用时间**。全部行情及基金公司行动通过 yfinance 下载，缓存于 `data_cache/`，输出原始下载时间。窗口包含截至信号日收盘已形成的行情，排除财报和需滞后发布的宏观序列。因输入为回溯下载，供应商修订历史和公司行动记录的风险仍在。
- **复权与拆分**。`auto_adjust=False` 读取 Yahoo 已拆分归一化的 OHLC。信号按前收盘和当日除权分配构造总回报。按除权日合成再投资将分配留在对应资产中，按开盘价调整持有份额，再以当日收盘估值。历史股数单位中的后续拆分倍数在相邻价格比率中抵消。`Adj Close` 仅用于独立核对复权差异。XLF 的 2016 年实物分派按 Yahoo 的拆分式记法处理。[Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html) · [XLF 分派公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
- **信号与成交**。每月第一个交易日收盘生成目标，下一交易日开盘成交。开盘价决定卖出及买入份额，成交日收盘只用于事后计值。每笔买卖按成交名义金额扣 2 bps 费用和 3 bps 滑点，先卖后买，买入规模受当时资金限制。允许模拟零碎份额，期初在样本首日开盘配置 BIL。换手率为双边成交额相对开盘调仓前资产价值的日均值乘以 252，成交笔数按 ETF 逐笔计，包含 BIL。
- **样本划分**。2008-01-02 起下载预热行情。正式回测为 2010-01-04 至 2026-06-01，其中样本内截至 2020-12-31，样本外从 2021-01-04 开始，分界日沿用已有仓位。样本外按固定规则走步更新，变体只跑样本内。样本早于论文发表，是回溯式时间留出。

时序扰动自检选用一次样本内调仓，截断成交日之后的行情并重写成交日收盘价。目标权重、开盘份额和成交额保持一致，收盘估值随之变动。

## 稳健性与风险

共六组策略参数。一组使用 `config.yaml` 的正式设定，五组样本内对照分别使用 210 日、294 日窗口，4%、6% 年化参考收益，或双倍费用及滑点。每组只改一个设定，正式结果固定使用默认配置。SPY 基准另计。

单个共同尺度难以表示各行业独立的冲击，有限候选集也可能遗漏尾部风险。较短的预测评分窗口会降低区块自助法区分混合族的能力。EM 有迭代上限，尾部求积、情景压缩和标量搜索均有近似误差。均值估计可能导致行业配置集中，参考收益可能使组合长期以 BIL 为主。实际开盘冲击、税费、最小成交单位，以及除权到实际收款之间的时差均可能使结果偏离模拟。

## 运行

在策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
