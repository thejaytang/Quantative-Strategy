# 1017_ on_consistency_of_optimal_portfolio_choi

研究状态为已回测，待 Gatekeeper 审查。

## 论文来源与策略思路

Edoardo Berton, Marzia De Donno, Marco Maggis (2025). *On consistency of optimal portfolio choice for state-dependent exponential utilities*. 对照 C439 的 2025 年原始预印本全文和 2026 年修订版。预印本采用 arXiv 非独占分发许可。[候选来源](https://arxiv.org/abs/2501.01748) · [2025 年全文](https://arxiv.org/html/2501.01748v1) · [2026 年修订全文](https://arxiv.org/html/2501.01748v2) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文在单风险资产、无风险债券、连续交易的完备布朗市场中最大化贴现终值的状态依赖指数效用。风险容忍度 `1/γ` 按风险中性测度下的随机微分方程演化。2025 年原文取 `η = 0, β = −θ/2` 构造跨期限一致的最优策略。2026 年修订版定理 3.1 在其假设下给出更广的一致性系数族，命题 3.5 用前向绩效条件选回这组特殊系数。论文以定理、证明及模型内的解析例子为主，未给出市场数据、样本区间、历史回测或 ETF 实施参数。

本策略保留「市场状态改变风险容忍度」和指数效用目标。SPY、IEF、BIL 分别代表美股、中期美债和短期国库券。每月用 SPY 最近 60 个交易日的总收益波动率 `σ` 估计市场状态，取 `γ = clip(8 × σ / 0.16, 2, 32)`。波动率走高时，风险容忍度 `1/γ` 下降，效用对亏损情景更敏感。IEF 有久期风险，因而与 SPY 一并纳入风险配置，BIL 作为防御资产和贴现基准。

每次求解使用截至信号日最近 252 个重叠的 21 交易日情景。对每个情景，以 ETF 的总收益增长因子除以同期 BIL 的增长因子再减一，将所得相对收益的样本均值向零收缩一半，同时保留情景中的股债联动与下行观测。SciPy 在非负、权重和为一的约束下最小化 `log(mean(exp(-γ × 相对组合收益))) / γ`。这是用历史情景求解的月度单期配置。波动率映射、情景窗口与约束是本项目预先设定的离散化假设。论文的风险中性测度、风险容忍度扩散过程和跨期限最优性证明均留在理论层面。

## 开源同类实现

使用论文题名、`2501.01748 implementation replication GitHub`、`exponential utility portfolio logsumexp CVXPY`、`PyPortfolioOpt max_quadratic_utility PyPI`、`Moreira Muir volatility managed portfolios GitHub` 和 `QuantConnect volatility managed portfolios` 检索论文及作者页面、GitHub、PyPI 和公开教程。未找到 C439 的配套策略代码。以下只参考建模思路，代码独立实现。

- **Luxenberg 与 Boyd 的指数效用示例。** 示例把高斯混合分布下的指数效用转为凸的 log-sum-exp 目标，并施加纯多头及预算约束。采用同一目标的数值表达，以逐期历史联合情景和当时的风险厌恶系数替代高斯混合模型及固定系数。仓库未标明代码许可证，未复制代码或示例数据。[Stanford CVX Group 仓库及示例](https://github.com/cvxgrp/exp_util_gm_portfolio_opt)
- **PyPortfolioOpt（MIT）。** 阅读了 `max_quadratic_utility` 的权重约束和风险厌恶参数。保留约束和风险厌恶参数的设计思路，使用原始指数效用处理经验分布，保留均值和协方差之外的情景信息。[实现](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **kkg98 的波动率管理复现实例。** 参考了用已观察的波动率调整后续敞口的时间对齐思路。本策略用波动率改变效用曲率，ETF 权重由联合情景求解。仓库未标明代码许可证，未复制代码或导入因子数据。[复现脚本](https://github.com/kkg98/volatility-managed-portfolios/blob/main/volatility_managed_portfolios.R)

## 数据、样本与执行

- 数据来自 Yahoo Finance 的 SPY、IEF、BIL 日线与公司行动，通过 yfinance 公共接口获取。BIL 的市场总收益兼作现金代理与超额夏普基准。模型只用 ETF 行情和分配数据，因此无需处理 C439 示例中 FRED 月频利率的发布日期。`data_cache/` 逐标的保留 yfinance 返回表的完整 CSV 序列化字节，首行为 `# fetched_at=<ISO time>`。[Yahoo Finance](https://finance.yahoo.com/) · [Yahoo 复权说明](https://help.yahoo.com/kb/SLN28256.html) · [yfinance 许可证（Apache-2.0）](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情预热始于 2007-07-02。回测交易日为 2010-01-04 至 2025-12-31。IS 截至 2017-12-29，OOS 从 2018-01-02 开始。OOS 延续 IS 末尾的仓位、现金和滚动窗口。默认规格预先固定。
- 每月第一个交易日收盘生成目标，默认等一个交易日，在下一交易日开盘模拟成交。用成交日开盘价和当时可用现金、既有仓位的开盘市值计算数量。每笔按开盘成交名义金额收 2 bps 成本和 3 bps 滑点，买卖均扣减，目标金额同时满足资金与费用约束。
- 使用 yfinance `auto_adjust=False` 的拆股统一口径开盘价和收盘价，分配额按除息日单列。收盘信号用 `(当日收盘价 + 当日分配额) / 前收盘价` 构建总收益。模拟成交用开盘价，除息分配在当日收盘按前收盘时的仓位计入现金，当日开盘不能使用该笔现金。闲置现金不计息。模型仅使用拆股统一口径数量，避免重复应用拆股比例。
- 对照为 60% SPY / 40% IEF 月度再平衡组合，使用相同资金、日历、执行和摩擦假设。超额夏普按日收益减 BIL 日总收益后年化。换手率为买卖名义金额之和除以交易前市值，再按年折算。每个有实际变动的 ETF 算一笔模拟交易。

## 稳健性与时间对齐自检

- `PARAM_COMBOS_TRIED: 7`，包括正式默认规格。样本内分别测试波动率窗口 45 和 75 日、基础风险厌恶 6 和 10、固定风险厌恶，以及费用和滑点同时加倍。各敏感性规格只接收截至 IS 分割日的数据，输出统一标记 `ROBUSTNESS (IS only)`。正式 `RESULTS_JSON` 始终来自默认参数。
- **信号滞后。** 检查信号与成交日期按交易日索引间隔为配置值。收盘指标只使用当前及历史观测，成交日收盘用于事后估值。
- **数据可得时间。** 日线收盘和当日分配信息在信号日收盘后处理。分配按除息日计入收益，除息日开盘成交的资金计算独立于该笔分配。模型只使用日线资料，无宏观发布数据。
- **拆股及复权。** 开盘成交数量使用未经过股息后复权的开盘价。信号用历史现金分配重建总收益，避免成交日收盘通过复权比例进入数量计算。核对了 BIL 在 2017-11-30 的并股记录及前后价格，Yahoo 行情已采用统一拆股口径。
- **样本隔离。** 程序对比仅用 IS 数据计算的默认目标与日收益，要求它们逐日等于全样本运行的 IS 前缀。OOS 只按预定规则更新过去数据的滚动统计量。

在本目录运行以下命令生成官方回测。程序以 `RESULTS_JSON` 结尾。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池由研究者事后固定，限于目前持续存在的基金，具有选择偏差和存续偏差。样本切分同样为回顾性设计，且覆盖的市场与利率制度有限。
- Yahoo Finance 历史快照可能事后修订，缺少逐日归档版本。拆股价格和分配额采用供应方统一口径。缺少交易所逐笔数据与实际分配到账日，市场数据误差和可得时间仍需结合原始公告核查。
- 用分数份额在单一开盘价模拟成交，按固定比例扣减交易摩擦。实际竞价深度、市场冲击、部分成交、最小单位、税费及开盘价可实现性均未建模。分配在除息日收盘按现金记入，可能早于实际支付日。基于分配再投入的总收益情景和持有部分闲置现金的成交模拟存在口径差异。
- IEF 的久期风险可能导致股债同时回撤。BIL 仍有短期利率、ETF 跟踪及流动性风险。重叠情景减少有效独立观测数，历史收益估计可能偏离下期分布。波动率冲击只有在月度信号和次日开盘后才反映在新配置中。
- 实证配置采用波动率启发式风险容忍度、三个 ETF、固定月度决策和纯多头约束，无法用来推断论文连续时间自融资策略的跨期限一致性或前向绩效性质。
