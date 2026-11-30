# 1003 多元区间风险价值与协方差配置

已回测，待审查。

## 论文与实现

Baishuai Zuo, Chuancun Yin, Jing Yao（2023），*Multivariate range Value-at-Risk and covariance risk measures for elliptical and log-elliptical distributions*。采用 arXiv 永久非独占分发许可。[arXiv:2305.09097](https://arxiv.org/abs/2305.09097)

第 2 节将 MRVaR 和 MRCov 定义为同一矩形事件下的条件均值向量和条件协方差矩阵，即每项资产收益同时落在各自边际分位数上下界内。第 4 节推导椭圆和对数椭圆族的解析式。第 5.2 节对 AAPL、CSCO、EBAY、INTC、SIRI 的 2020–2021 年日对数收益进行多元 Student-t 极大似然拟合，比较不同上尾分位区间下的静态有效前沿。原例未报告滚动持有期、样本外交易、费用或具体价格供应商。[论文全文](https://arxiv.org/html/2305.09097)

本策略研究常态共振区间的分散化效果。每月滚动使用截至信号日收盘的最近 252 个交易日行情，在各资产各自的 15% 至 85% 分位数之间筛选**所有资产同时满足**的日期。用通过筛选的日对数总收益计算条件均值与样本协方差，对后者加入 10% 对角收缩。仅做多，权重和为一，单项配置权重上限 40%。先求最小区间方差的权重，再选择从该点到最高可行区间均值的中点作为目标收益，并最小化区间方差。保留日期少于 24 天时跳过当月再平衡。区间、回看期、权重约束与选点规则为预先固定的研究设定。

## 开源同类实现

按论文题名、`2305.09097 replication code GitHub Zenodo supplemental`、`MRVaR MRCov portfolio`、`double truncated covariance GitHub PyPI` 和 `QuantConnect Quantopian multivariate range value at risk covariance` 查找作者代码、复现包、PyPI 和示例。未找到直接实现同一多元条件矩和有效前沿的公开复现。以下参考均未复制代码。

- Riskfolio-Lib（BSD-3-Clause）。查看 `VRG` 和 `CVRG` 实现及教程目录。它们用一维组合收益序列的两端分位风险构造风险量。本策略以同一联合事件计算资产向量的均值和交叉协方差。[代码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py) · [教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- PyPortfolioOpt（MIT）。查看 `efficient_return`，参考按目标收益求最小方差的设定。本策略使用 SciPy 求解带区间条件矩和单项权重上限的等式约束，并按历史时序模拟成交。[代码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- quarks（GPL-3）。其历史模拟侧重单序列 VaR 和 ES 的一步预测，提供了滚动历史风险估计的参照。[项目](https://github.com/cran/quarks)
- Quantopian 的 VaR / CVaR 教学笔记（未找到明确授权）。历史分位数示例使用单序列，本策略使用多资产共同日期。[教学笔记](https://notebook.community/quantopian/research_public/notebooks/lectures/VaR_and_CVaR/notebook)
- QuantConnect 的 Value At Risk 指标文档（文档仓库 Apache-2.0）。用于对比滚动 VaR 的输入窗口，未使用其代码、数据或模型。[指标文档](https://www.quantconnect.com/docs/v2/writing-algorithms/indicators/supported-indicators/value-at-risk)

## 数据、时序与运行

- 资产池固定为 SPY（美国股票）、EFA（北美以外的发达市场股票）、IEF（美国中期国债）、GLD（黄金）、DBC（大宗商品）。SPY 为买入并持有基准，BIL 的复权日收益为超额夏普比率的短债代理。
- 全部价格来自免费的 Yahoo Finance，通过 yfinance（Apache-2.0）的会话和行情解析器读取公开日线，无需密钥。`data_cache/` 将原始 JSON 响应无损保存在 CSV 字段中，同时保存报价及公司行动表。每个 CSV 的首行记录 UTC 抓取时间，同一缓存快照可离线复跑。[yfinance](https://github.com/ranaroussi/yfinance)
- 请求行情范围为 2014-01-01 至 2025-12-31（含），2014–2015 年用于预热。样本内为 2016-01-04 至 2023-05-31，样本外为 2023-06-01 至 2025-12-31。分界取预印本发表后的第一个月界。样本外组合继承已有份额和现金，估计窗口按时间向前滚动。
- 月末收盘后形成信号，默认于下一交易日开盘模拟成交。从当时开盘价和现金预算确定数量，先卖后买，资金不足时同比例缩减买入。单边手续费 3 bps，按含滑点成交额收取。买价上移、卖价下移各 5 bps。基准首次开盘建仓采用同样费用，随后持有。闲置现金不计息，使用小数份额。换手率为开盘双边成交名义金额除以当日调仓前组合价值，再以 252 交易日年化，包含首次建仓。
- 数量和估值用 Yahoo 拆股调整后的开盘与收盘价，信号采用包含现金分派的日对数总收益。除息日以开盘前的份额确认分派，并在当日开盘成交后将其计入现金。BIL 用 Yahoo `Adj Close` 的日变化衡量，仅用于绩效统计。

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`，包含默认规格与四个样本内对照。分别将区间改为 10%–90% 和 20%–80%，使用未截取的 252 日窗口的均值和协方差，以及将手续费和滑点同时加倍。四个对照均只运行到样本内边界，官方 `RESULTS_JSON` 使用默认规格。
- 信号时点与发布时滞。模型仅使用截至月末收盘的市场日线和当期除息事件，收盘数据可得后才形成信号。成交日收盘只用于估值。模型没有使用宏观数据、财报或以 BIL 当日收益作为信号。
- 拆股与分派。报价和分派使用 Yahoo 一致的拆股单位。信号中的历史价格变化采用相邻交易日比率，统一的拆股缩放会抵消。成交数量只使用开盘价。分派在开盘成交后计入现金，BIL 使用的厂商复权价只进入绩效统计。
- 样本隔离。默认区间和配置规则先固定再运行，稳健性只使用 IS 数据。OOS 每次估计只使用该信号日及以前的窗口。
- 实测对照。截断到 IS 边界、扰动 OOS 的收盘价与分派、统一缩放资产的拆股单位，并检查期初成交量、现金、样本内结果和重复离线运行的一致性。

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池为事后选取且覆盖全期的存续产品，可能有幸存者及资产选择偏差，缺少当时的产品名录和退市历史。
- 样本外分界为事后设置。样本期限与资产数量有限，经历的市场状态有限。滚动 OOS 仅检验这一历史路径。
- 原论文的多元 Student-t 拟合、解析矩、原始股票、上尾区间、静态前沿图和无权重约束的解均未复现。历史联合筛选会减少有效样本，常态区间会忽略尾部联动，条件均值与协方差在剧烈变盘时可能失稳。权重上限、收缩及前沿选点都影响配置。
- 简化开盘成交假设：可按同一开盘价标记和逐项成交，先卖后的资金可立即使用，支持小数份额。固定成本未建模盘口、冲击、成交容量、税和结算等待。分派于除息日成交后计入现金，实际到账可能更晚。
- Yahoo 快照可能有补录、历史报价修订和公司行动修订。数据和分派事件没有当时版本，yfinance 的公开行情接口也可能变化或限流。
- SPY 基准承担不同资产敞口，比较无法单独识别区间风险模型的作用。BIL 受费用、价格噪声及短债久期影响，是短债代理。DBC 的商品期货移仓及 GLD 的持有费用均已反映在价格历史中，相关结构风险仍存在。
