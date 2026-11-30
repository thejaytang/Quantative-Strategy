# 610_weighted_selection_from_elliptical_distr

研究任务 JOB-20261125-quant-strategy-burn，候选 C205。已回测，待审查。

## 论文与实现

Weighted selection from elliptical distributions: a stochastic representation and an application to portfolio separation。Nils Chr Framstad，2026。[arXiv:2610.11822](https://arxiv.org/abs/2610.11822)

第 2 节给出加权选择椭球分布的仿射表示。对选择变量重加权后，椭球残差的方向仍均匀分布且独立于选择变量和半径，选择变量与半径之间可以相关。第 3 节利用这一结构证明，当散度矩阵满足正定条件时，一阶随机占优意义下需要 `2 + rank(M)` 个基金。在满秩的双因子情形，基金包括一个无风险机会、一个由位置项决定的基金和两个因子基金。论文没有实证数据、样本区间、估计方法、交易规则或参数。第 4 节的多期讨论还依赖逐期独立抽样、中间消费或自由处置、以及位置项尺度在实现后可观测等条件。[论文全文](https://arxiv.org/pdf/2610.11822)

1. 每个月末以截至当日收盘的 63 个交易日总回报构造两个状态变量。其一是 TLT 与 SHY 的对数总回报差，用作久期环境代理。其二是 DBC 的对数总回报，用作商品趋势代理。久期代理衡量 ETF 相对表现，和国债到期收益率之差的经济含义有差异。
2. 以最近 252 个已完整观测的开盘到开盘区间估计各风险 ETF 相对 BIL 的超额收益。将每段收益与该段进场前的收盘状态配对，用岭回归估计位置项和因子载荷，以收缩后的残差协方差代理椭球散度。按历史状态与当前状态的高斯核距离重加权，并混入 25% 的等权分布。保留历史状态与对应的标准化残差半径，为每个配对生成方向均匀的正反情景。
3. 用残差散度加因子载荷外积和作为度量，构造三个风险基金。市场基金方向来自位置项，两个因子基金方向来自载荷，取向由重加权后因子均值的正负决定。将理论中的有符号方向投影为全额配置、纯多头且单只 ETF 上限 40% 的基金，与 BIL 组成四个基金。调仓目标以 5 个百分点的网格搜索，最大化年化情景超额均值减去 CDF 差惩罚，并限制相对 BIL 的年化下行半偏差不超过 10%。CDF 差取组合相对 60% SPY／40% IEF 在五个离散阈值上的平均正差。该筛选是有限情景下的一阶随机占优近似，允许存在 CDF 交叉，无法用于证明严格占优或约束下的基金分离。

## 「开源同类实现」

- 原论文专用实现或复现包 `none found`。检索了 arXiv、SSRN 与 GitHub，使用完整论文标题、`2610.11822 Framstad GitHub replication`、`weighted selection elliptical portfolio separation code`。另检索了 `stochastic dominance portfolio optimization GitHub`、`QuantConnect Quantopian Sortino portfolio optimization notebook` 和 `PyPI EfficientSemivariance`，用于寻找同类实现。[arXiv](https://arxiv.org/abs/2610.11822) · [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7625859)
- StochasticDominance.jl（CC BY 4.0）。阅读了收益最大化教程与实现，借鉴在同一组加权情景中比较组合与基准的思路。其优化器支持高阶占优约束，当前实现采用一阶 CDF 差的有限阈值罚项，配合论文导出的基金方向与滚动情景。[仓库](https://github.com/rajmadan96/StochasticDominance.jl) · [实现](https://github.com/rajmadan96/StochasticDominance.jl/blob/main/src/OptimizationMeanReturn.jl) · [教程](https://rajmadan96.github.io/StochasticDominance.jl/dev/tutorial/tutorial3/)
- PyPortfolioOpt（MIT）。阅读了 `EfficientSemivariance.efficient_risk`，借鉴给定下行半偏差上限后最大化收益的结构。这里使用相对 BIL 的情景超额收益、情景概率以及四基金网格，原实现使用 CVXPY 和等权历史收益观测。[PyPI](https://pypi.org/project/pyportfolioopt/) · [实现](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_semivariance.html)
- QuantConnect 的 Sortino 笔记提供月度滚动估计的参考。其输入为 Alpha Streams 策略曲线，目标为 Sortino 比率。这里使用公开 ETF 行情以及前述情景约束，并按下一开盘模拟成交。[研究文章](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/) · [笔记入口](https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/p1)
- R 包 `sn`（GPL-2 或 GPL-3）提供特定偏椭球族的拟合和抽样工具。这里通过状态重加权与经验半径直接构造情景，第三方材料仅用于研究参考，策略代码独立编写。[CRAN](https://cran.r-project.org/web/packages/sn/index.html)

## 数据、样本与复现

- yfinance 免费日线，风险资产为 SPY、IWM、EFA、EEM、IEF、TLT、LQD、GLD、DBC、VNQ。BIL 是现金基金和超额 Sharpe 的参照。SHY 只用于状态变量。基准按相同的月度节奏与摩擦配置 60% SPY、40% IEF。[yfinance 参数文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 下载区间为 2008-01-02 至 2025-12-31，含预热。样本内为 2010-01-04 至 2017-12-29，样本外为 2018 年首个交易日至 2025-12-31。样本外接续样本内的组合，逐月只使用当时已知的数据重新估计。样本外是相对于参数设定和滚动估计的历史留出期，整个样本都早于论文发布。
- 使用 `auto_adjust=True` 的拆股和分配调整开盘价、收盘价计算总回报比例。成交模拟用开盘估值并允许分数份额，分配按总回报口径隐含再投资。每一单边成交名义额计 5 bps 费用和 5 bps 滑点，包含 BIL 和基准的成交。先从开盘资金扣除买卖摩擦并求解可用金额，现金余额始终非负。换手为买卖名义额之和除以调仓前开盘市值，再按 252 个交易日年化。成交笔数按实际变动的标的计数。
- 在本目录运行以下命令。行情与首次拉取时间缓存在 `data_cache/`，最后一行输出默认配置的 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自检与稳健性

- **信号滞后**。月末收盘后生成目标，默认在下一交易日开盘执行。调仓前的隔夜收益归旧组合，开盘至收盘收益归新组合。成交量只由上期市值、当日开盘价和当时可用现金决定。单次调仓检查中，扰动成交日收盘价后开盘成交输入逐项一致。
- **数据可用时点**。状态只使用截至信号收盘的 ETF 日线，训练标签最晚在信号日开盘完成。策略无宏观数据发布时间、修订版本或财报滞后依赖。
- **拆股与调整**。同一标的始终使用同口径的调整开盘价和收盘价。状态、估计和估值均基于相对价格变化，未来公司行动对此前价格的共同缩放在比例中抵消。单次信号检查中，逐标的缩放价格和扰动信号日后的价格均得到相同目标。数据源的历史订正仍可能改变重新下载的数据。
- **样本内／样本外**。默认参数事先固定。样本内单独截断重跑的所有逐日结果须与全程回测的样本内切片逐项一致。所有备选配置仅用样本内区间，正式输出始终来自默认配置。
- **组合数 `PARAM_COMBOS_TRIED: 6`**。包括默认配置、核带宽 0.8 与 1.2、下行半偏差上限 8% 与 12%，以及费用和滑点分别提高至 15 bps 的情形。每次只改变一项模型设定或成本情形，结果在运行输出的 `ROBUSTNESS` 段落。

## 风险

按研究时仍存续、具有长历史的 ETF 构建固定资产池，可能有幸存者偏差和选择偏差。单窗口估计可能对市场结构突变滞后，均匀方向和经验半径可能低估尾部共振。下行约束作用于单日情景，实际组合持有期接近一个月，仍会面临回撤。BIL 本身有波动，商品 ETF 会受到期货换月影响，ETF 开盘成交还受价差、流动性和市场冲击约束。固定费率与总回报再投资是回测假设。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
