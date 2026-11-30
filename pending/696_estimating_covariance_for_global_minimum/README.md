# 696_ estimating_covariance_for_global_minimum

研究用途。已回测，待 Gatekeeper 审查。

## 论文与策略

**Estimating Covariance for Global Minimum Variance Portfolio: A Decision-Focused Learning Approach**，Juchan Kim、Inwoo Tae、Yongjae Lee，2025。 [arXiv 摘要](https://arxiv.org/abs/2508.10776) · [全文](https://arxiv.org/html/2508.10776v1)

论文用 DLinear 将历史日收益映射到下三角矩阵 `L`，以 `LLᵀ` 构造半正定协方差，并按相对特征值阈值截断以稳定求解。作者使用允许负权重的解析全局最小方差组合（GMVP），以预测权重在未来实际协方差上的方差减去事后最优方差作为训练损失。实验用 Kenneth R. French 49 行业组合、2025 年 4 月按市值选出的标普成分股和道指成分股，剔除了有缺失或高度相关的个股。论文报告的原始收益区间为 2010–2024 年，列出的测试切分止于 2023 年 12 月 29 日。主要评价指标为实现波动率。论文也指出，部分梯度推导所需的非平凡零空间假设在实际数据上可能不成立，空头端的风险控制较弱。 [论文第 3–6 节](https://arxiv.org/html/2508.10776v1)

本研究沿用以未来实现方差训练协方差估计器的思路。快速和慢速窗口各取收益协方差前三个主成分，并用对角残差补回各资产的边际方差。两条估计的混合比例由近期与长期总方差的对数比决定。模型也学习向对角矩阵收缩的强度。每次训练只拟合三个系数，将目标权重代入后续持有期的实现协方差计算方差，以同期等权组合的方差总和作为尺度。事后最优方差在每个训练样本中是常数，省去它会保留对系数的优化目标。内层直接求解仅做多、权重和为 1、单资产目标权重上限为 25% 的最小方差问题。外层在给定活跃约束下通过最优性条件求导，并施加 L2 正则化。实现用 PCA 替代 DLinear，用月度开盘窗口构造标签，属于公开 ETF 上的简化研究。

## 开源同类实现

对 C265 作者代码与复现包的检索结果为 `none found`。检索词包括 `"2508.10776" github code`、`"Estimating Covariance for Global Minimum Variance Portfolio" replication package`、`Juchan Kim Inwoo Tae Yongjae Lee DLinear GMVP`；另检索了 GitHub、PyPI 和 QuantConnect 的 GMVP、PCA 协方差清洗与组合优化示例。

- **RIEnet（MIT）**。读了模型说明、`RIEnetLayer` 和方差损失函数。该实现用循环网络调整谱成分，再用解析 GMV 权重在实现协方差上计算方差。参考其谱清洗与决策损失的组合。本实现用低维状态混合和带上限的二次优化。 [GitHub](https://github.com/bongiornoc/RIEnet) · [模型源码](https://raw.githubusercontent.com/bongiornoc/RIEnet/main/rienet/trainable_layers.py) · [损失源码](https://raw.githubusercontent.com/bongiornoc/RIEnet/main/rienet/losses.py) · [PyPI](https://pypi.org/project/rienet/)
- **PyPortfolioOpt（MIT）**。读了 `risk_models` 与 `min_volatility`。参考其将协方差估计和权重求解分开的结构，以及带边界、权重和为 1 的方差目标。这里用 SciPy 求解，并按组合实现方差学习协方差参数。 [GitHub](https://github.com/PyPortfolio/PyPortfolioOpt) · [风险模型](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [优化器](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **QuantConnect LEAN（Apache-2.0）**。考察其以历史收益矩阵和目标收益约束构造组合的示例。此处为纯方差目标，使用独立的滞后开盘成交模拟。 [文档](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models) · [示例源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py)
- 另外浏览了矩形交叉协方差清洗、随机矩阵阈值清洗和 PCA 因子解释示例。本研究用同一资产池的方阵，并从组合实现方差学习混合比例。 [CrossRIEnet](https://github.com/bongiornoc/CrossRIEnet) · [RMT 清洗](https://github.com/jeandelhaye/rmt-covariance-cleaning) · [PCA 组合示例](https://github.com/k-dickinson/optimized-portfolio-pca)

以上为方法参考，策略代码独立编写。

## 数据与执行

- 数据为 yfinance 的公开美元日频开盘、收盘和公司行动数据，缓存于 `./data_cache/`。资产池为最初的九个美国 SPDR 行业 ETF、美国国债 ETF IEF 和 TLT，以及黄金 ETF GLD。基准在同一资产池按月等权调仓，应用相同成本和执行规则。BIL 日总收益只用于计算超额夏普。 [yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/yfinance.functions.html)
- 自 2008-01-01 请求数据用于预热和初次训练，首个交易日为 2008-01-02。报告区间为 2013-01-02 至 2025-12-31，IS 截至 2019-12-31，OOS 从 2020-01-02 开始。这是依据 2025 年论文做的回顾性研究，OOS 指模型拟合之外的历史区间。
- 每月第一个交易日开盘模拟成交。信号及权重使用该开盘前一交易日收盘及此前数据。开盘用已有头寸的开盘估值、现金与当日开盘价格计算数量。先卖后买，每边对实际成交额扣 5 bps 成本及 5 bps 滑点。模拟支持零碎份额，空余现金不计息。两次调仓之间的权重随价格变化，摩擦在成交时计入。收盘只用于成交后的估值及后续信号。
- `auto_adjust=False` 读取已按拆股归一的报价。用除权日的股息和资本利得分配调整该日收益的上一收盘基数，等价于按理论除权价把分配再投回原资产。分红归入除权日回报，此假设忽略实际付款、结算和税费。未来拆股引起的报价统一缩放会在相邻价格的收益比率和当日开盘成交份额计算中抵消。供应商可能修订历史报价和公司行动记录。 [Yahoo Finance 调整规则](https://help.yahoo.com/kb/SLN28256.html)
- 资产池固定于样本起点前已有实盘历史的 ETF。用实际基金价格可避开把今天的股票成分名单回填到早年的做法，但这组基金由现存产品回顾性选出，仍有基金选择及幸存者偏差。行业划分与基金成分可随时间改变。

## 时间因果性自查

1. **信号滞后**。各滚动收益窗以信号日收盘结束。成交索引至少晚一个交易日。开盘数量取决于当时的开盘报价与除权调整后的头寸，收盘价格在确定成交额后进入估值。
2. **数据可用时间**。收盘行情在当日收盘后使用，开盘行情只用于成交及历史标签。策略仅使用市场行情与除权日公司行动，无宏观或财报发布序列。训练标签由两次调仓开盘之间的日开盘至开盘收益构成，须在拟合前已完成。
3. **拆股与复权**。每期收益只使用相邻报价与当期除权事件。拆股遵循供应商的统一份额基准，程序检查有拆股记录的报价是否出现疑似重复或未调整的拆股跳变。
4. **IS 与 OOS**。IS 每年首次调仓前按当时可用的标签扩展拟合。首次 OOS 调仓前进行最后一次拟合，标签最晚须在 IS 内结束，其后学习系数冻结。OOS 的滚动协方差继续只使用届时可见的历史收益。脚本会将完整路径的 IS 调仓权重与独立截断在 IS 的同参数重放逐月比较，并核对 OOS 的拟合截止日。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 7`。预设默认快速窗口 63 日、慢速窗口 252 日、保留 3 个主成分。IS 敏感性分别测试 2 或 4 个主成分和 210 或 294 日慢速窗口。另用 IS 检验只用慢速 PCA 的无训练版本，以及默认策略的双倍成本和双倍滑点。每次只变动说明中的一项。同一参数的 IS 时间边界重放和等权基准不构成额外参数组合。`RESULTS_JSON` 使用预设默认参数。

风险主要来自低波动目标对长期债券和防御板块的偏重、股债相关性快速转向、训练标签数量有限、下一交易日开盘跳空，以及固定摩擦低估压力期的执行成本。当样本日期跨过历史报价修订时，清空缓存重取数据可能改变回测结果。年化换手按买卖成交额之和除以成交前开盘组合价值计算，计入首次建仓。成交数按 ETF 每次有实际份额变动计数。超额夏普以每日组合收益减 BIL 收益后计算。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
