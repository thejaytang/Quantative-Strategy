# 1018 · 子样本特征向量重叠与最小方差

已回测，研究用途，待 Gatekeeper 审查。

## 论文与策略

C440。*Eigenvector Overlaps of Random Covariance Matrices and their Submatrices*，Elie Attal, Romain Allez，2025。采用 arXiv v1 及其非独占分发许可。[论文](https://arxiv.org/abs/2501.08768) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文研究矩形矩阵 `Xₜ = A + Bₜ/√N` 的奇异向量与其行列子矩阵奇异向量的重叠，其中 `A` 是确定性矩阵，`Bₜ` 的元素为独立布朗运动。作者从奇异值和奇异向量动力学推导三个联合预解式的耦合方程，求得谱主体内的渐近重叠。零信号时退化为 Marchenko–Pastur（MP）情形。图 1 用合成矩阵核对该特例，取 `M=300`、`N/M=0.9`、保留行比例 `0.8`、保留列比例 `0.4`、噪声时间 `3`。论文没有证券行情样本、组合优化目标或交易规则。[论文全文](https://arxiv.org/html/2501.08768v1)

本回测借用完整窗口与其子矩阵的重叠概念，选择同一资产列上的两个连续半窗。每月末按过去 63 个交易日的成交额中位数，从固定的 64 只美国大盘股候选池选择前 50 只。按过去 252 个交易日的日对数总收益，在全窗和两个半窗内分别去均值及标准化，再分解相关矩阵。通过单位噪声方差的 MP 上缘 `(1 + sqrt(p/(n−1)))²` 区分大特征值和噪声谱，其中 `p` 是资产数，`n` 是当前窗口的观测数。

对全窗的每个大特征值方向，分别计算它投影到各半窗大特征值子空间的平方范数，取两个投影分数的较小值。子空间投影允许方向变号及子空间内旋转。将全窗噪声特征值合并为其均值，并按投影分数缩减大特征值超出噪声均值的部分。重构后恢复单位对角线及全窗的各股样本波动率。用该协方差求纯多头最小方差权重，权重之和为一，单只股票目标上限 10%。研究设定来自候选条目及本实现。经验投影、缩减规则和组合约束均为本回测定义。

## 开源同类实现

- Riskfolio-Lib（BSD-3-Clause）。阅读 `denoiseCov` 与 `denoisedCorr`，参考按相关矩阵压平噪声谱并恢复个股波动率的流程。该库用核密度拟合 MP 噪声尺度，本策略用单位噪声方差的理论上缘，并增加半窗投影来缩减大特征值。与原论文相比，该库提供实用的协方差估计器，论文则推导相关随机矩阵的渐近重叠。实现独立编写。 [源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- Alexarmanto 的 Finance_Random_Matrix_Theory（未找到明确许可）。阅读其谱裁剪源码及滚动配置 notebook，参考重构后恢复单位对角线和在历史窗口内比较协方差估计器的思路。该项目用经验校准的噪声边界和无约束配置。本策略固定公式边界，缩减不稳定的主方向，使用纯多头约束和次日开盘数量模拟。该项目与本策略都在真实行情上应用谱裁剪，原论文的图 1 使用合成矩阵。仅参考方法。 [项目](https://github.com/Alexarmanto/Finance_Random_Matrix_Theory) · [谱裁剪源码](https://github.com/Alexarmanto/Finance_Random_Matrix_Theory/blob/main/src/rmt_cleaning.py) · [滚动回测 notebook](https://github.com/Alexarmanto/Finance_Random_Matrix_Theory/blob/main/notebooks/04_backtest_results.ipynb)
- 检索了 QuantConnect Research（Apache-2.0）和 Quantopian Research（未找到明确许可）的公开索引，未找到直接计算 C440 子矩阵重叠的实现。未引用其代码、数据或结果。 [QuantConnect 索引](https://github.com/QuantConnect/Research) · [QuantConnect 许可证](https://github.com/QuantConnect/Research/blob/master/LICENSE) · [Quantopian 索引](https://github.com/quantopian/research_public)
- 作者发布的代码或复现包未找到。检索词包括 `Eigenvector Overlaps of Random Covariance Matrices and their Submatrices Attal Allez GitHub code replication`、`2501.08768 Attal Allez simulation code`、`Marchenko Pastur covariance clipping minimum variance Riskfolio GitHub PyPI` 和 `QuantConnect Quantopian random matrix covariance denoising notebook`。

## 数据、样本与成交

- 使用免费 Yahoo Finance 日线与分配事件，经 yfinance 取得。网络集中于脚本的数据获取区，匿名调用 Yahoo Finance 图表接口。缓存逐标的保存 yfinance 原始返回表的 CSV 序列化，首行标记 UTC 抓取时间。BIL 同时提供交易日历和超额夏普的同期收益。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance) · [yfinance 许可证（Apache-2.0）](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 下载 2011-01-01 至 2025-12-31，2013 年前的行情用于预热。IS 为 2013-01-02 至 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。OOS 连续使用 IS 末的仓位和现金。基准为同一月度候选排序前 50 股票等权，使用相同的成交、现金分配和摩擦模型。
- 每月最后一个交易日收盘生成目标，默认滞后一个交易日，在下月首个交易日开盘成交。开盘价格及当时可用资金确定数量。佣金和滑点分别为每边 5 bps，均按成交名义金额计扣。买卖总额加双边摩擦受开盘资金约束，允许碎股，现金非负且不计息。期末仓位按收盘价计值。
- `auto_adjust=False`。使用 Yahoo 按拆股统一单位的开盘、收盘和成交量，每日信号收益使用 `log((Closeₜ + 当日分配)/Closeₜ₋₁)`。模拟在除息日收盘将分配记给前一日收盘仍持有的单位，之后才可用于买入。信号、成交和统计均不使用含分红回溯调整的 `Adj Close`。
- 年化因子为 252 个交易日。超额夏普先逐日扣除 BIL 总收益，再按差值序列的波动率计算。最大回撤以每段起点和之后的历史峰值计算。换手为买卖名义金额之和除以各自成交前的开盘组合价值后年化。交易笔数按实际发生数量变化的标的逐笔计数，忽略数值误差内的调整。所有回测指标由脚本输出。

在此目录执行命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。计入一组默认参数及四组仅用 IS 数据运行的变体，包括 210 日和 294 日全窗、取消重叠缩减的标准 MP 裁剪，以及佣金和滑点同时加倍。样本内的默认参数重跑用于逐日一致性检查。等权基准单独报告。
- 信号窗口以月末收盘结束。成交发生在之后的开盘，尺寸只读开盘价及之前的仓位与现金。成交日收盘价用于收盘估值和此后的信号。
- 流动性排名和协方差只读取当时已收盘的日线和已生效的分配。模型没有财报或宏观发布时间依赖。BIL 的同日收益仅用于事后计算超额表现。
- 统一拆股单位的价格只参与收益比率、成交量匹配的成交额以及同单位数量计价。未来拆股引起的历史同比例换算在这些计算中抵消。`Adj Close` 未参与计算。校验报错不会使用未来行情补价。
- 样本内改动实际调仓日的收盘价、成交量和分配，核对该日的目标权重、开盘成交数量、换手和交易笔数均相同。另对 AAPL 的价格、分配和成交量作相应的拆股单位换算，日收益、流动性输入和逐日模拟结果一致。模拟调仓逐次检查现金下限。
- 默认参数在运行前固定，稳健性变体只接收截至 IS 末日的行情及预热数据。默认完整回测与截断数据上的默认跑法逐日完全一致。OOS 沿用参数，按当时信息滚动估计。

## 已知缺陷与局限

- 无独立非作者审查
- 固定候选池由事后选定的长期存续美国大盘股票构成，月度流动性排名只在池内进行。当前 Yahoo 图表接口对 BK 的完整查询和分段查询均未返回行情，因此将 BK 从候选池剔除。缺少时点标普 100 名单、退市股票和历史成分变动，存在幸存者偏差和样本选择偏差。
- IS/OOS 分界为回顾性约定，两个阶段都包含论文发布前的历史。OOS 是固定配置的历史留样，并非前瞻试验。基准只控制同一资产暴露和摩擦，无法衡量所有可替代风险模型。
- 开盘完全成交、碎股及线性交易摩擦是简化。分配在除息日收盘计入现金，忽略实际支付日、受限资金的结算时间、现金利息、税费、停牌的执行处理、容量及冲击成本。10% 约束只作用于调仓目标，实际权重可随价格漂移。
- Yahoo 历史报价、成交量和公司行动可能被修订，快照缺少历史版本。价格、成交量与分配的拆股口径依赖供应商，特殊分拆、证券更名和非现金分配可能未准确反映。遇到必需行情缺口脚本报错，BIL 与所有股票共同漏报的交易日可能无法发现。
- 原论文的高斯布朗运动、固定比率大维极限、删除资产列、左右奇异向量及交叉重叠、联合预解式推导和合成模拟均未复现。本策略对历史收益的相关矩阵用 MP 边界作启发式筛选，并缩减谱上缘之上的方向，论文的重叠公式针对谱主体。有限样本、厚尾、波动聚集及随时间变化的相关性会影响分类。全窗包含两个子窗，重叠有机械相关性，且取较小投影可能压低新出现的真实风险因子。[论文](https://arxiv.org/abs/2501.08768)
- 最小方差配置可能向低波动股票和行业集中，个股 10% 上限没有行业约束。在风险结构突变或持续上行市场中，可能经历显著亏损或跑输等权组合。
