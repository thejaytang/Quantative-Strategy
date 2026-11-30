# 670 高维协方差估计与 ETF 最小方差组合

## 论文来源

**High-dimensional covariance matrix estimators on simulated portfolios with complex structures**，Andrés García-Medina，2024（arXiv 预印本）。[候选 C247 原链接](https://arxiv.org/abs/2412.08756) · [全文](https://arxiv.org/html/2412.08756v1) · [2025 年期刊版](https://doi.org/10.1103/PhysRevE.111.024316)

论文模拟完全嵌套、单因子和对角三种协方差结构，比较样本协方差、收缩和两步估计对最小方差、纯多头最小方差及分层风险平价的影响。实证部分使用 Yahoo Finance 2012-01-03 至 2021-12-30 的标普 500 成分股调整收盘价，剔除缺失率达到 5% 的资产，并以最近有效值填补剩余缺失，形成 441 条日收益序列。论文用 882 个交易日估计滚动风险，用 756 个交易日估计年度逐步前推组合，并比较换手、集中度和已实现风险。估计器的相对表现依赖协方差结构和分配目标，论文也指出两步确定性等价估计的理论性质仍待研究。[论文第 III、VII–IX 节](https://arxiv.org/html/2412.08756v1)

## 策略和简化

1. 每月末用最近 84 个交易日的日总收益计算样本相关矩阵。对距离 `1 − 相关系数` 做平均连接聚类，用两个资产首次合并时的距离重建相关矩阵，再乘回样本波动率得到协方差矩阵。
2. 以 Ledoit–Wolf（2020）解析非线性收缩重新估计每个特征值，保留聚类后协方差矩阵的特征向量。谱密度和希尔伯特变换均只使用当前窗口，去均值后有效样本数为 83，资产数为 42，两者比值约 0.51。为避免矩阵退化，收缩前的特征值下限设为平均样本方差的 `1e-8`。[两步估计前作](https://arxiv.org/abs/2212.14650) · [解析收缩第 4.7 节](https://www.ledoit.net/Analytical_AoS_2020.pdf)
3. 用 SLSQP 求解权重合计为 1、单只权重在 0% 至 15% 之间的最小方差组合。模型只估计风险，省去预期收益估计。基准每月把同一资产池调回等权，采用相同的成交时点、成本和滑点。

本策略采用原文的「先聚类，再按谱收缩」顺序和纯多头最小方差目标。第二步用核密度解析估计近似原文 LP 收缩的目标，省略原文的 Stieltjes 变换数值实现、确定性等价估计和合成样本比较。资产池改为跨资产 ETF，回看窗口按资产数与观测数的量级关系缩短，并采用月频调仓与单只权重上限。原论文的实证结论对应其个股样本和年度调仓设定。

## 开源同类实现

- 作者的实证补充仓库包含标普 500 日收益数据和引用说明。本文通过仓库确认实证数据产物，使用独立下载的 ETF 数据重跑。[García-Medina 数据补充库](https://github.com/agarciam/High-dimensional-covariance-matrix-estimators-on-simulated-portfolios_empirical_data)
- Ledoit 与 Wolf 的 MATLAB 实现 `QIS.m` 通过逆特征值平滑和迹归一化做二次逆收缩，提供了有效样本数和谱重建的对照。本策略独立实现 2020 年的 Epanechnikov 核版本，并将其应用在聚类过滤后的协方差上。仓库标注 MIT，`QIS.m` 文件标注 BSD-2-Clause。[covShrinkage 仓库](https://github.com/oledoit/covShrinkage)
- Matz Haugen 的 Python `nonlinshrink` 用原始观测矩阵估计谱密度和希尔伯特变换，区分满秩和奇异场景。本策略直接输入聚类后的谱，仅使用有效样本数大于资产数的分支，并按论文公式独立实现稳健的核尾部计算。PyPI 发布元数据标注 MIT。[源代码仓库](https://github.com/matzhaugen/analytic_shrinkage) · [PyPI](https://pypi.org/project/nonlinshrink/)
- Bongiorno 与 Challet 的 GPL 软件包 `bahc` 对重复抽样的层级矩阵取平均。它提供了平均连接过滤的对照。本策略每个窗口保留一棵树，第二步使用解析谱收缩。[bahc 源码](https://github.com/cran/bahc)
- PyPortfolioOpt（MIT）的教程和风险模型展示了收缩协方差与组合优化器的接口。库提供线性收缩和 HRP，本策略把平均连接过滤和解析非线性收缩串联后求解有上限的最小方差权重。[PyPortfolioOpt](https://github.com/PyPortfolio/PyPortfolioOpt) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- QuantConnect 研究示例使用 SLSQP 构建杠杆 ETF 的风险平价组合，提供了组合权重约束和求解器用法的对照。本策略使用纯多头方差目标、免费的 Yahoo 日线与次日开盘成交。[QuantConnect 研究示例](https://www.quantconnect.com/research/17879/a-risk-parity-approach-to-leveraged-etfs/)

上述实现用于比较估计和求解方法。代码依照公开公式独立编写。

## 数据和执行

- 使用 yfinance 从 Yahoo Finance 获取 42 只美国上市基金及 BIL 的美元日线和公司行动。资产池覆盖美国行业及风格、海外股票、债券、房地产及商品，代码列表见配置。BIL 总收益仅用于计算超额夏普。完整价格面板缓存于 `data_cache/`，缺少行情时停止计算。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/yfinance.functions.html)
- 预热期从 2011-01-03 开始。回测为 2012-01-03 至 2025-12-31，样本内截至 2018-12-31，样本外从 2019-01-02 开始。正式路径连续运行，样本外承接样本内既有仓位并继续按滚动窗口估计。
- 每月最后一个交易日收盘后计算目标权重，默认延迟一个交易日，在下一交易日开盘成交。已有仓位承担隔夜变化，模拟器按开盘可用现金与卖出所得、当日开盘价和目标权重计算份额，随后以当日收盘价计值。每笔买卖按绝对金额扣除 3 bp 费用及 5 bp 滑点，同步缩放目标金额以覆盖摩擦，保持现金非负。
- `auto_adjust=False` 返回的开盘和收盘使用 Yahoo 的拆并股统一口径。以昨收减除息日分红和资本利得派发作为当日总收益的分母。隔夜使用当日开盘除以此分母，日内使用当日收盘除以开盘。分派在除息日按总收益惯例等效再投资，实际派付和结算间隔由该简化省略。[NYSE Arca 公司行动指引](https://www.nyse.com/publicdocs/nyse/markets/nyse-arca/2025_NYSE_Arca_Listed_ETP_Compliance_Guidance_Letter.pdf)
- 换手按每笔买卖的绝对金额除以当日开盘调仓前组合价值，按 252 个交易日年化。成交笔数按发生资金变化的单资产方向计数，包含初始建仓。夏普用日均收益除以日波动率后年化，超额夏普用相对于同期 BIL 的日收益差按相同方法计算。

## 前视自检与稳健性

- **信号与成交**。逐个检查月末窗口的最后收益日期与成交开盘日期。改动样本外首个成交日的收盘价，重新计算该日及之前的目标和开盘成交金额，结果一致。
- **数据时点**。信号只用截至信号日收盘的价格与已生效分派。除息日调整使用上一交易日收盘和开盘生效的公司行动，宏观、财报和价格代理 BIL 均不参与建模。Yahoo 历史快照存在后续修订风险。
- **拆并股**。检查样本中的拆并股日开盘与前收比值。按资产统一缩放历史开盘、收盘和分派后，隔夜与收盘总收益比值保持一致。
- **样本分界**。截断数据至样本内结束日后重跑默认规则，所得样本内目标和完整逐日记录与连续路径的样本内部分一致。所有替代设定的估计与成交都止于样本内结束日。
- `PARAM_COMBOS_TRIED: 5`。一次正式设定、两次相邻窗口（70 日、100 日）、一次仅用平均连接过滤，以及一次费用和滑点均加倍的压力测试。等权基准是固定参照。正式输出始终使用配置中的默认设定。

## 风险

固定名单由今天仍有可用历史的基金组成，存在幸存者与事后选池偏差。多只基金可能暴露于相同的利率、市场或信用因子，单只权重上限无法限制整个风险因子的集中度。估计依赖短窗口内相关结构的延续，股债联动、市场流动性或货币条件突变均会削弱风险预测。商品基金的展期和基金费用已反映在历史价格中，税费、市场冲击和真实开盘成交容量仍会影响实际结果。

## 复现

在本目录运行以下命令。终端输出样本内稳健性、样本内外及全期绩效、等权基准和末行 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
