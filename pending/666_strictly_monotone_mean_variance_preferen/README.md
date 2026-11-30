# 666_ strictly_monotone_mean_variance_preferen

研究策略，已回测，待复核。

## 思路与论文

Strictly monotone mean-variance preferences with applications to portfolio selection — Yike Wang, Yusha Chen, Jingzhen Liu, Zhenyu Cui，2024。使用同一 arXiv 记录中 2026 年 4 月修订的 v3 正文。 [arXiv](https://arxiv.org/abs/2412.13523) · [v3 正文](https://arxiv.org/html/2412.13523v3)

传统均值–方差目标对极高的单个情景收益可能给出负的边际效用。论文式 (5) 对每个情景的概率密度乘数设置正下限，因此即使某个情景的收益已很高，继续改善它仍然提高效用。第 3 节用三个五状态的假设例子说明这一点，分别包含一项或两项风险资产，未使用市场数据，也没有历史回测区间。无约束模型要求定价密度满足矩条件；密度下限过高时，论文的例子出现无解。

本实现采用单期的变分目标和定理 2.9 的截断条件。每月用最近 252 个交易日末尾形成的 252 个等概率情景，每个情景是截至该日的 21 个交易日累计总回报。在给定组合权重时，令情景收益为 `x`，通过排序求出 `c` 使 `Y = max(ζ, c − θx)` 的平均值为 1。然后用解析梯度在权重非负、总和不超过 1 的约束下最大化 `mean(Y × x) + mean((Y − 1)²)/(2θ)`。默认 `θ = 10`、`ζ = 0.50`，取自论文第 3.3 节和表 5(d)。选用 21 日情景对应月度持有期，场景连续滚动会互相重叠。权重余量为零息现金，不加杠杆。月度重算是对单期模型的应用，省略论文的连续时间控制及其无约束线性系统。

## 开源同类实现

原文配套代码或直接复现为 `none found`。检索范围包括 arXiv 正文及条目、GitHub、Zenodo、PyPI 和 QuantConnect／Quantopian 的笔记本及教程。检索词包括 `"2412.13523" GitHub code replication`、`"strictly monotone mean-variance" Wang Chen Liu Cui code`、`"monotone mean-variance" Maccheroni truncated quadratic utility Python` 和 `"monotone mean-variance" portfolio PyPI QuantConnect Quantopian`。

- Riskfolio-Lib（BSD-3-Clause）的 `wc_optimization` 使用盒形或椭球形集合描述均值和协方差的不确定性。参考其在组合约束内求解最坏情形效用的建模思路。本实现的不确定性来自论文对历史情景的概率重加权和二次惩罚。 [源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- QuantConnect Research 笔记本（Apache-2.0）用 SLSQP 和非负权重约束构造均值–方差有效前沿。参考其约束求解方式。本实现用简单总回报情景和严格单调目标，每月以当时可用的滚动样本求解，并在滞后开盘执行。 [笔记本](https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb) · [许可证](https://raw.githubusercontent.com/QuantConnect/Research/master/LICENSE)

代码独立编写。回测使用本文档所述的数据与执行规则。

## 数据与执行

- 仅使用 yfinance 免费日线及公司行动数据。股票为 SPY、EFA、EEM，国债为 IEF、TLT，其余为 GLD 黄金、DBC 商品和 VNQ 房地产。BIL 总回报用于计算超额夏普，不参与配权。首次拉取的快照保存在 `data_cache/`，后续运行读取同一快照及其抓取时间。
- 预热数据从 2007 年 7 月起请求。正式样本为 2009-01-02 至 2025-12-31，IS 为 2009–2017 年，OOS 为 2018–2025 年。等权对照用相同资产池、执行时点和费用。
- 在每月最后一个交易日收盘截取信号，默认下一交易日开盘执行。以当日开盘市值计算分数份额对应的交易金额。佣金单边 5 bp，滑点单边 3 bp，均按双向实际成交金额扣减。先用卖出所得并扣除佣金及滑点，再在预算内完成买入，日内余量留作现金。开盘成交后的头寸才计入当日开盘至收盘收益。
- 使用 `auto_adjust=False` 的拆股调整价格，避免再套用拆股因子。现金分红和资本利得分配按除息日开盘对旧头寸再投资，以相邻价格比构造前向总回报。回测假设除息日即时再投资，不模拟实际到账日、税费或整数份额。后发生的拆股对先前相邻价格施加的共同单位变化在比值中抵消。Yahoo 的历史价格和公司行动可能事后更正。 [Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 年化按 252 个交易日计算，换手率按开盘买卖绝对金额之和除以开盘组合市值后年化。`n_trades` 按标的成交记录计数。普通夏普使用日收益，超额夏普使用组合与 BIL 的日收益差，各自以对应日序列的样本标准差归一化。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`，含默认组合。其余六组只运行 IS：固定其余参数，分别测试 `θ = 8、12` 和 `ζ = 0.40、0.60`，另测佣金和滑点同时翻倍，以及去掉密度约束的传统均值–方差。默认参数在运行前确定，等权组合是基准。

- **信号时间**　所有情景窗口均截至信号日收盘。默认月末信号在下一交易日开盘成交。开盘分配函数的输入是旧头寸的开盘市值、现金、目标权重及费率，当日收盘只用于成交后估值。
- **可用时间**　信号只用已收盘日线和截至当日生效的公司行动。开盘估值使用除息日已知的分配金额。没有宏观、财报或其他有发布滞后的输入，BIL 只在收盘后计算表现指标。
- **拆股与复权**　确认使用同一拆股单位下的价格比。分配仅在除息日生效，未读取 `Adj Close` 计算信号或开盘数量。
- **IS 与 OOS**　稳健性循环的模拟输入截断于 2017 年底。正式组合跨越分割日继续运行，OOS 每次只用该次信号日前已有的历史情景，不重置头寸、不使用全样本拟合，也不从 OOS 选择参数。

## 风险

固定使用今天仍在交易的 ETF 是事后选择，存在生存者偏差。OOS 是按时间划分的历史模拟，其中部分年份早于论文发表。样本中的重叠情景并非独立观测，历史窗口无法涵盖未发生的尾部风险。严格单调只约束对给定情景的偏好，并不限制回撤。权重允许集中到一种资产。商品展期、资产相关性的变化、开盘流动性和实际股息到账时间均可能影响结果。固定滑点没有反映压力期冲击。

## 运行

在本目录运行以下命令，终端最后一行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
