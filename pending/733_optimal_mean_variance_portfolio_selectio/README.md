# 状态切换冲击下的股债均值–方差配置

策略 `733_ optimal_mean_variance_portfolio_selectio`，研究用途，已回测，待 Gatekeeper 审阅。

## 论文与实现

**Optimal mean-variance portfolio selection under regime-switching-induced stock price shocks**，Xiaomin Shi、Zuo Quan Xu，2025。[arXiv](https://arxiv.org/abs/2507.19824)

论文第 2 节将状态内的布朗扩散、泊松跳跃与状态切换时的价格跳跃分开。在从状态 `i` 切换到 `j` 时，额外价格冲击的方向和幅度可依赖 `i → j`。投资者可观测状态，在给定期末期望财富的条件下最小化期末财富方差。第 3、4 节用配方法推导预承诺最优反馈和有效前沿。只做多时，核心 Riccati 系统含 `2ℓ` 个耦合非线性方程。论文假设有限状态连续时间马尔可夫链及确定性、有界的分状态系数，未给出数据集、样本期、回测、参数校准或代码。作者将非马尔可夫模型和更一般的随机系数留给后续研究。[论文全文](https://arxiv.org/pdf/2507.19824)

本策略用 SPY 的日总回报拟合双状态高斯马尔可夫切换模型，均值和方差均随状态变化。用截止信号日的 252 个交易日拟合，预测从窗口末端的过滤概率出发。窗口内部的平滑联合概率只用于估计历史 `i → j` 的股债超额收益矩，不会跨越信号日。留在原状态的收益矩向滚动合并样本收缩，切换收益矩向目标状态的留驻收益矩收缩，先验权重均相当于 15 个交易日。切换冲击以两个方向各自的条件均值和协方差体现，状态内的跳跃归入经验收益分布。

按转移矩阵递推 21 个交易日的日超额收益之和，纳入路径造成的跨日相关和不同路径之间的方差。收益均值向零收缩 50%，协方差向自身对角矩阵收缩 15%。用 SciPy 求解单期均值–方差效用，风险厌恶系数为 5，个别风险 ETF 权重上限 70%，风险权重合计最多 100%，剩余部分配置 BIL。模型拟合失败时使用同窗口的合并超额收益矩，脚本报告正式路径上触发该回退的次数。该方法是固定参数的离散滚动近似，省略连续时间 Riccati 求解、期末目标约束与状态完全可观测假设。预测用日超额收益之和，实际回测计入开盘换仓与日复利。

## 开源同类实现

以论文标题、`2507.19824`、`Shi Xu replication code` 检索 arXiv、作者机构页面和 GitHub，以 `regime switching portfolio optimization`、`Markov mean variance asset allocation` 检索 GitHub、QuantConnect 教程及 PyPI。原论文的正式实现或复制包未找到。以下实现仅供方法参考，策略与回测代码均独立编写。

- Giorgio Costa 的 **RS-Portfolio-Opt-Python**，Apache-2.0。阅读了 HMM、因子模型及优化模块。该实现用状态概率合并矩，并计入状态均值差异对总方差的贡献。本策略直接对 ETF 相对 BIL 的收益估计分状态对的矩，使用滚动日频数据和路径递推。Costa 的法国学派因子数据和行业组合未用于回测。[GitHub](https://github.com/gcosta151/RS-Portfolio-Opt-Python)
- **Regime-Switching Tactical Asset Allocation**。阅读了过滤器、组合构建与回测模块。参考了历史窗口内部的参数估计与决策时点过滤概率的区别，以及使用漂移后仓位计算换手。该项目采用按目标状态估计的收益矩、波动率目标和月收益回测。本策略增加方向性切换冲击与逐日路径递推，逐日模拟下一开盘的成交。仓库未见许可证，使用方法思路。[GitHub](https://github.com/cookfishbro/regime-switching-allocation)
- **Portfolio Optimizer** 以市场特征划分状态，再按概率混合两个已求解组合。本策略先合并预测分布，再求一次权重。**Regime-switching Fixed Income Allocation** 展示债券板块切换和宏观叠加，本策略从股债行情与状态对估计冲击。两者仅用于比较方法。[Portfolio Optimizer](https://github.com/MaximusAnax/portfolio_optimizer) · [Fixed Income Allocation](https://github.com/SighFTW/regime-switching-fi-allocation)
- **QuantConnect Hidden Markov Models** 展示了两状态、方差切换的 `MarkovRegression` 和 SPY/TLT 状态轮动。本策略使用窗口末端的过滤概率，以联合状态概率估计股债收益矩，权重为连续值。[QuantConnect](https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models)
- **statsmodels** 文档提供最大似然、Hamilton 过滤和 Kim 平滑的库接口，本策略通过已装库调用。**PyPortfolioOpt** 和 **hmm-regime** 分别供均值–方差优化和滚动状态估计的包级比较，实际求解器为 SciPy，状态估计使用 statsmodels。[statsmodels 教程](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html) · [statsmodels PyPI](https://pypi.org/project/statsmodels/) · [PyPortfolioOpt PyPI](https://pypi.org/project/pyportfolioopt/) · [hmm-regime PyPI](https://pypi.org/project/hmm-regime/)

## 数据、成交与前视自查

- **数据与样本**。使用 yfinance 的免费日线开盘价和收盘价。SPY 为美国大盘股票，IEF 为中期美国国债，TLT 为长期美国国债，BIL 为短期美国国库券 ETF。行情自 2007-06-01 起，暖机后按 `config.yaml` 自 2008-09-01 至 2025-12-31 取实际交易日。数据快照和原始抓取时间保存在 `data_cache/`。
- **信号滞后与成交**。每月首个交易日开盘成交，使用前一个交易日收盘及以前的数据。按成交日开盘给旧仓重新计价并确定成交量，历史仓位承担过夜涨跌，新仓承担开盘后涨跌。手续费 5 bp、滑点 5 bp，买卖各按实际单边成交金额扣除。成交金额通过费用后的自融资约束求解，允许小数份额，现金不为负，未配置余额不计息。基准为 60% SPY、40% IEF，按相同时间与费用再平衡。
- **数据可得时间**。模型从已结束的 ETF 日线取价。BIL 是同时观察到的短债代理，也是现金配置品种和超额 Sharpe 的比较序列。模型没有宏观数据、财报、国债利率发布日期或数据版本输入。
- **拆股与分红**。`auto_adjust=True` 将开盘与收盘调至同一拆股和分配调整口径。只使用价格比值。未来公司行为对把两端同时缩放的因子在比值中抵消。跨除息或拆股日的比值在生效时反映调整，成交日收盘仅在成交后的计价使用。该总回报近似隐含分配再投资。[Yahoo 调整价格说明](https://help.yahoo.com/kb/SLN28256.html)
- **样本内外分离**。样本内截至 2017-12-31，样本外从 2018-01-01 至 2025-12-31，边界取实际交易日。滚动时只向前纳入当时已收盘的数据，样本外延续样本内的持仓。规格在运行前固定，稳健性只读取切分日前的数据。样本外为历史留出评估，部分日期早于论文发表。

## 稳健性与口径

`PARAM_COMBOS_TRIED: 7`，包含正式规格、样本内回看期 210 与 294 日、样本内风险厌恶 4 与 6、样本内移除切换日额外收益矩，以及样本内手续费和滑点分别翻倍。每次只改一项。移除切换冲击时仍估计状态概率，按目标状态的留驻矩预测切换日。固定股债基准独立于策略参数试验。

以 252 个交易日为年化基数。超额 Sharpe 使用组合日收益减去 BIL 日收益，再按差额的样本标准差缩放。回测起始日的 BIL 比较收益从开盘算至收盘，两者起点一致。换手为每笔买卖成交金额占成交前开盘组合价值的比率之和，再年化。成交笔数按实际发生变化的 ETF 计，包含初始建仓。终值按收盘计价。

## 风险与局限

固定 ETF 组合避免了用今天的成分股回填历史，但资产池由研究者事后指定，存在 ETF 存续偏差和资产选择偏差。状态不可直接观测，切换日较少，参数可能不稳。股债相关性、久期风险和市场流动性会随时间变化。模型把状态外的剩余日收益视作条件独立的创新项，不能描述所有尾部依赖。ETF 复权快照可被供应方修订，实际分红到账时点、开盘流动性、冲击成本和税费也可能与回测假设不同。

## 运行

在本目录运行以下命令。标准输出包含样本内、样本外、全样本和基准指标，末行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
