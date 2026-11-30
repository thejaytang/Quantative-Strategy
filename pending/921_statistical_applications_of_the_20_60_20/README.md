# 921 · 20/60/20 条件协方差配置

已回测 · 待审查（JOB-20261125-quant-strategy-burn / C348）

## 研究来源

*Statistical applications of the 20/60/20 rule in risk management and portfolio optimization*，Kewin Pączek, Damian Jelito, Marcin Pitera, Agnieszka Wyłomańska，2025。arXiv 预印本 v1，CC BY 4.0。[候选来源](https://arxiv.org/abs/2504.02840) · [论文全文](https://arxiv.org/html/2504.02840v1)

论文第 5 节使用 Yahoo Finance 的个股和指数数据。第 5.1–5.2 节用日频、周频等收益检验中心段的近似正态性，并研究中心段与全样本方差之间的厚尾差异。第 5.3 节用六篮标普 500 成分股在 2014–2024 年及两个五年子区间比较条件与普通 Markowitz 配置。权重以 120 个交易日估计，每 60 个交易日更新一次。作者将实证定位为示例，并指出存活偏差、未计交易成本和缺少危机环境识别等局限。[论文第 5 节](https://arxiv.org/html/2504.02840v1#S5)

## 方法与实现差异

在每个滚动窗口内，按 SPY 的日总收益对历史交易日排序。保留 20% 和 80% 次序统计量之间的中心 60% 观测，同一组日期用于全部资产。用中心段均值估计预期收益。按论文式 (5)、(16)–(19)、(25)，在中心协方差上加 (1/s − 1) × Var(SPY｜中心段) × ββᵀ，将共同市场因子的方差扩回无条件尺度。s 是标准正态中心段的方差，β 是中心段资产收益对 SPY 的线性斜率。窗口内的极端日期仍参与 SPY 均值计算，也都计入组合实际经历的回测收益。

采用论文的 120 日窗口、60 日更新和日收益门槛 max(3 × 窗口内 SPY 均值, 0.0005)。用 SPY 代理标普 500，配置 1998 年起设立的九只美国行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。权重非负、加总为 1，调仓目标中单只上限为 30%。门槛可达时用 SciPy SLSQP 求满足门槛的最小方差组合。门槛达到或超出可达上限时，用受上限约束的最大估计均值组合，收益相等时按配置中的资产顺序处理。论文允许卖空并使用解析权重，回测在这里采用上述约束和成交模型。

## 开源同类实现

搜索覆盖作者与论文编号、GitHub 复现、PyPI、公开教程和 QuantConnect／Quantopian 组合示例。论文完整复现代码的结果为 none found。使用的检索词包括 `2504.02840 GitHub replication code`、`Pączek Jelito 20/60/20 quantile conditional covariance`、`Riskfolio Gerber covariance`、`PyPortfolioOpt efficient_return` 和 `QuantConnect Quantopian mean variance portfolio optimization`。

- **PyPortfolioOpt（MIT）**。阅读了 `efficient_return` 的权重约束、收益下限和可达性检测，以及风险模型的半协方差。这里独立实现有上限的优化和不可达边界解，风险矩阵采用论文的 SPY 条件重建。[优化器](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_frontier.py) · [协方差模型](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/risk_models.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Riskfolio-Lib（BSD-3-Clause）**。Gerber 实现展示了从收益分段估计稳健相关性的方法，其阈值逐资产设定。这里用共同市场基准的次序统计量分段，并按论文重建协方差。[Gerber 源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/GerberStatistic.py) · [许可证](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **Quantopian algorithm-component-library（仓库未标示许可证）**。示例以普通样本协方差和矩阵逆求无权重边界的有效前沿。仅作方法对照，实现沿用论文的条件估计和本回测的有界权重。[组合代码](https://raw.githubusercontent.com/quantopian/algorithm-component-library/master/portfolio_allocation.py) · [仓库](https://github.com/quantopian/algorithm-component-library)

模型与回测代码独立编写。行情客户端使用现有环境中的 yfinance（Apache-2.0）。[yfinance 许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)

## 数据、区间与成交

- 通过 yfinance 获取美国 ETF 的美元日线及除权事件。窗口预热从 2013 年开始。原始 yfinance 表完整序列化为 `data_cache/` 下的 CSV，第一行保留 UTC 获取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 全期为 2014-01-02 至 2026-11-24。IS 为 2014-01-02 至 2025-03-31，OOS 为 2025-04-01 至 2026-11-24。组合、滚动窗口和 60 日调仓节奏跨分割日连续推进。
- yfinance 以 `auto_adjust=False` 返回已按拆分统一单位的开盘价和收盘价。用前收盘价减当日除息及资本利得分派作除权基准，计算隔夜与收盘到收盘的总收益。日内使用当日收盘价除以当日开盘价。该方法在总收益价格上计价，分派按除权日再投资假设处理。
- 默认用成交日前一个交易日收盘及更早数据估计权重，开盘成交用当时开盘价值确定数量。按单边成交金额同时扣除佣金 5 bps 和滑点 5 bps。成交由自身的开盘市值和现金支付，组合允许小数份额，剩余现金利息设为零；未成交日权重随市值漂移。
- SPY 买入持有按同样的起始开盘及费用计算，结果覆盖全期。超额夏普用组合日收益减 BIL 日总收益，BIL 首日从开盘计算，其余日为收盘到收盘。以 252 个交易日年化。换手为买卖成交额绝对值之和除以调仓前开盘组合价值再年化。交易笔数按调仓日和标的计数，忽略小于等于开盘组合价值 10⁻¹⁰ 的数值误差。

### 在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

共运行 7 种策略设定（`PARAM_COMBOS_TRIED: 7`），包括默认设定和六个仅在 IS 回测的比较项。比较项分别将回看窗口改为 90 或 150 日、每侧剔除比例改为 15% 或 25%、改用普通无条件均值及协方差、或将佣金和滑点各提高到 10 bps。各比较项使用同一标的池和调仓日历。官方结果始终使用默认设定。

- **信号滞后。** 滚动估计截至成交日前一交易日收盘。成交规模只依赖旧仓、现金、当日开盘价和当日开盘已生效的除权信息。成交日收盘价用于计价。
- **发布时间。** 价格信号使用已收盘的 ETF 行情，模型不接入宏观数据或财报。分派按开盘已生效的除权日入总收益口径。BIL 仅用于事后度量。
- **拆分与调整。** 开盘和收盘在同一拆分调整单位。历史报价整体缩放在收益率中抵消，成交成本与名义金额成比例。对比同一快照中的 Yahoo 调整收盘收益，检查拆分和除权附近的连续性。
- **IS/OOS 分离。** 六个对照只计算至 IS 末日。正式设定不按对照或 OOS 表现选取，OOS 权重继续逐期使用截至当时的窗口。用 IS 截止快照重算默认路径，核对与完整快照上同日期的权重和回测序列。

## 已知缺陷与局限

- 无独立非作者审查
- 行业 ETF 池为事后指定的固定范围。基金在样本起始前已存在，但这无法消除存活和选池偏差，也未用逐日成分名单或追补后发行的行业 ETF。标普行业分类变更会改变基金的实际暴露。
- OOS 是回溯设定的历史窗口。样本限定于美国行业，OOS 时段较短，结果可能受当期风格和市场环境影响。未复现论文的六篮个股、允许卖空的解析解、模拟厚尾检验或不同频率的统计图。
- 正态方差扩展的理论依赖联合正态假设。中心样本较少，估计对窗口、尾部取舍和相关结构变化敏感。未建模危机中的尾部相关性和流动性恶化。门槛过高时的最大均值组合可能频繁集中，协方差在该边界解中不起作用；调仓间的权重漂移也可能超过目标上限。
- 开盘估值、成交数量和成交价格来自同一次理想化开盘。模拟允许小数份额、同步支付和即刻再投资分派。省略价差动态、市场冲击、容量、税费、实际派息到账时差及尾盘流动性。真实开盘无法保证按当日首笔价格同时完成全部买卖。
- Yahoo 历史快照没有逐日版本档案，报价、拆分与分派记录可能事后修订。拆分单位依赖 Yahoo，特殊公司行动按其历史标记处理。必需标的缺少会话报价会中止计算。若同一天全部标的同时缺失，日线快照本身不能识别该缺口。
- SPY 与九只 ETF 的可用行业范围和权重结构不同。BIL 的价格波动、管理费和分派处理会影响用它估计的超额夏普。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
