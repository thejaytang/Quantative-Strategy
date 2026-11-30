# 994_ dynamically_optimal_portfolios_for_monot

研究策略，已回测，待审。

## 论文与策略

*Dynamically optimal portfolios for monotone mean--variance preferences*，Aleš Černý, Johannes Ruf, Martin Schweizer，2025。实现依据 2025 年 3 月提交的 v1 全文，采用 arXiv 永久非独占许可。 [候选原始来源](https://arxiv.org/abs/2503.08272) · [v1 全文](https://arxiv.org/html/2503.08272v1)

普通二次效用会降低特别高的情景收益的评分。论文式 (1.5) 将收益在效用达到上限处截断，第 2.4 节在独立增量价格模型中求局部最优风险敞口，定理 2.16 的动态头寸随当前收益与效用饱和点之间的剩余距离缩放。第 4 节采用四状态双资产模型、单资产跳扩散模型和离散跳跃构造等例子，讨论解的非唯一性、跳跃造成的 MV 与 MMV 差异，以及累计局部效用发散时的情形。论文没有市场数据样本期、实际成交规则或历史回测。

本实现将式 (1.5) 应用于滚动 ETF 情景。每周以信号日及之前最近 252 个交易日分别作为情景结束日，每个情景为各 ETF 同期五日总收益向量 `r`。求解 `mean(max(1 − r·λ, 0)²) / 2` 的最小值，约束 `λ ≥ 0` 且 `sum(λ) ≤ 20`。`λ` 表示每单位目标差额的风险资产敞口。用 SciPy SLSQP 和解析梯度求解，每个情景等权。

每季度首个周度调仓，以该次信号对应的组合收盘价值 `V₀` 设置目标 `G = 1.05 × V₀`。同一季度后续信号使用当时组合收盘价值 `V`，将 `λ` 乘以相对差额 `max(G / V − 1, 0)`。若总权重超过 100%，等比例缩至 100%。周度信号达到目标时，在对应开盘降至零风险资产，并持有现金至下个季度重置。回测保留全部实际模拟损益，截断用于局部效用。窗口、敞口上限、季度目标和调仓频率均为本研究在回测前固定的规则，论文没有对应的实盘参数。

## 开源同类实现

论文官方代码和直接复现包为 `none found`。检索了 arXiv 的正文和条目、GitHub、Zenodo、PyPI 及 QuantConnect／Quantopian 风格的教程与笔记本。检索词包括 `"2503.08272" github code replication portfolio Černý Ruf Schweizer`、`"2503.08272" site:github.com OR site:zenodo.org OR site:pypi.org monotone code`、`"truncated quadratic utility" portfolio github package python R monotone mean-variance`、`site:pypi.org portfolio "monotone mean-variance" truncated quadratic lower partial moment` 和 `site:quantconnect.com OR site:quantopian.com "monotone mean-variance" OR "truncated quadratic" portfolio notebook`。

- PyPortfolioOpt `EfficientSemivariance`（MIT）按每行情景计算跨资产合成收益，并用辅助变量计量低于给定基准的平方缺口。参考其情景矩阵的表达方式。本实现直接对风险敞口计算解析梯度，以论文的饱和点为阈值，将局部解用于季度价值差额的反馈规则。 [源码](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_semivariance.py) · [许可证](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Riskfolio-Lib `Portfolio.optimization` 的 `SLPM`（BSD-3-Clause）对低于最低收益门槛的组合情景缺口建模。参考其将下行风险写成组合情景约束的思路。本实现直接最小化局部平方缺口，省去独立的预期收益目标，并根据实际模拟路径重算风险预算。 [源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [许可证](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)

仅参考上述数学建模思路。优化器、调仓和回测代码均独立编写。

## 数据、执行与指标

- Yahoo Finance 免费 ETF 日线与分配数据通过 yfinance（Apache-2.0）抓取。风险资产池为 SPY、QQQ、IWM、TLT、GLD，分别覆盖美国大盘、纳斯达克 100、美国小盘、长期美国国债和黄金。现金收益设为零，BIL 只用于超额夏普。每个标的的原始 yfinance 表及 UTC 抓取时间保存在 `./data_cache/`。 [yfinance 文档](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 下载范围为 2007-06-01 至 2025-12-31。正式计分始于 2009-01-05，IS 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31，沿用分割日前已有的头寸和季度状态。SPY 基准在同一计分起点开盘买入后持有，采用同样的成本及滑点。
- 每周首个交易日开盘执行。默认信号滞后一个交易日，使用上一交易日收盘及以前的价格情景和组合价值。成交数量以执行日开盘估值及该时点的资金确定。单边佣金 5 bp、滑点 5 bp，均按实际成交名义额扣除。用开盘资金平衡式求扣除摩擦后的配置金额，并将未使用的资金留作现金。建模采用分数份额。
- `auto_adjust=False` 取 Yahoo 的拆股调整开盘价和收盘价，`repair=False` 保留下载口径。旧头寸于除息日开盘即刻再投资现金分红及资本利得分配。隔夜因子为 `(开盘价 + 当日每份分配) / 前收盘价`，日内因子为 `收盘价 / 开盘价`。新买入份额从开盘起计算损益；分配只计一次。信号与回测都使用同一标的的相邻价格比。
- 资金从首日开盘的单位初值起算。年化采用 252 个交易日，回撤纳入各计分段起始价值。普通夏普以日收益的样本标准差归一化；超额夏普用同期组合日收益减 BIL 日总收益，并以该差值的样本标准差归一化。`turnover` 为买卖双向名义额除以成交前开盘组合价值后年化。`n_trades` 按调仓日和标的计数，剔除不超过开盘组合价值 `1e-8` 的数值残差。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 8`，含正式配置。样本内逐项检查 189 与 315 个交易日的窗口、4% 与 6% 的季度目标涨幅、双倍佣金与滑点、去掉效用截断，以及用固定初始差额配置风险资产。固定差额对照沿用截断效用，只去掉季度差额反馈。每组稳健性模拟的数据都截断于 IS 终点。正式 `RESULTS_JSON` 对应预设配置，SPY 买入持有是基准。

- **信号滞后和成交数量**　逐次确认局部情景与组合状态截至滞后收盘。扰动成交日收盘后，该次信号和成交数量保持一致，适用的当日收盘估值随之改变。
- **数据可用时点**　信号只使用已经收盘的行情和截至当日生效的公司行动。模拟在除息日开盘使用该日分配额，前提是分配已公布。数据中没有公告发布时间，故无法逐笔还原首次公开时点。BIL 只用于收盘后的指标，策略没有宏观或财报数据输入。
- **拆股与复权**　确认实际行情以同一单位计价，分配与日线同单位。对每个标的的历史价格与分配施加固定单位倍数后，收益因子、成交与表现保持一致。历史拆股调整的共同单位倍数在适用比值中抵消。
- **IS／OOS**　将 IS 数据单独截断重跑，并逐日核对正式路径的 IS 部分。正式配置跨分割日连续运行，各次 OOS 配置仅用当时已知的滚动情景。所有参数敏感性比较均限于 IS。

## 复现

在本目录运行下列命令。输出包括数据抓取时间、复权口径、样本内稳健性、正式三段指标和 SPY 基准。最后一行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池为事后选择且使用仍有行情的产品，存在幸存者偏差。美国股票敞口可能重复，SPY 基准与跨资产策略的风险构成也不同。
- IS／OOS 为回顾性时间切分，部分 OOS 日期早于论文发表。整个设计属于历史研究，无法排除事前研究构思受已知历史影响。
- 五日情景互相重叠，和周度实际持有期的长度也可能因假日而有差异。收益可有时变和序列相关，历史窗口无法代表未知冲击；局部最优权重可能随短期相对收益变化而集中。
- 论文的独立增量半鞅、连续时间随机指数、从零初始资金效用到全局 MMV 的缩放、分离测度及全局单调夏普比率均未复现。固定季度目标、每周观察、资金上限与现金锁定属于离散约束下的近似。模拟在距目标扩大时可能加仓，跳空和周内回撤仍可能造成损失。
- 成交按统一开盘报价模拟，滑点与佣金固定。结果未计入真实集合竞价成交、部分成交、成交量限制、市场冲击、税费及整数份额。现金按零收益处理，除息日即时再投资也忽略资金实际到账日。
- Yahoo 的历史行情、分配与拆股记录可能事后更正。快照没有历史版本与当时公告时间；共同缺失的市场交易日也可能无法从标的间的日历比对中识别。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
