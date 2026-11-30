# 841_transfer_learning_for_portfolio_optimiza

研究状态为新策略，待审查。

## 思路与论文

来源为 Haoyang Cao、Haotian Gu、Xin Guo、Mathieu Rosenbaum（2023）的 *Transfer Learning for Portfolio Optimization*。论文许可为 CC BY-NC-ND 4.0。 [arXiv:2307.13546](https://arxiv.org/abs/2307.13546)

论文第 2.2 节先在源域估计均值和协方差，优化多头夏普比率，再在目标域最大化夏普比率并惩罚权重与源组合之间的平方距离。论文还用源组合夏普比率的倒数与两域高斯分布的 Wasserstein-2 距离来衡量迁移风险。跨国和跨行业实验的源训练样本为 2000 年 2 月至 2020 年 2 月，目标训练样本为 2015 年 2 月至 2020 年 2 月，目标测试样本延续至 2021 年 9 月。跨频率实验使用 2016 至 2020 年间的股票日内和日线数据。论文报告的迁移效果随市场、行业和采样频率而变。第 3 节用目标测试样本计算迁移风险，因此这些实验中的风险指标只能作为事后诊断。 [原论文第 2 至 4 节](https://arxiv.org/pdf/2307.13546)

本实现按同一行业对齐美国源域和全球目标域 ETF。每个信号日用截至该日的 756 个交易日的源域收益估计年化均值和 Ledoit–Wolf 收缩协方差，在全投资、纯多头约束下求最大夏普权重。以截至该日的 252 个交易日的目标域收益估计目标均值、协方差及同维高斯分布。优化以零利率为参照。单期目标为最大化目标域年化均值与波动率之比，再减去与源权重的 L2 平方距离乘以有效系数。有效系数等于论文的基准系数 0.20 乘以截断到 0 至 1 的源夏普比率，再除以 1 加上由目标域总波动尺度（协方差矩阵迹的平方根）归一化的 Wasserstein-2 距离。源夏普非正时关闭迁移。本实现采用论文的权重迁移，并在估计两域协方差时单独收缩。

## 开源同类实现

通过 arXiv 代码索引、GitHub、PyPI、教程和 QuantConnect 研究示例检索。论文专属实现或复现包，none found。检索词包括 `"Transfer Learning for Portfolio Optimization" "2307.13546" code replication`、`"Haotian Gu" portfolio optimization GitHub` 和 `monthly ETF portfolio optimization Ledoit Wolf walk-forward QuantConnect PyPI`。

- PyPortfolioOpt（MIT）。阅读了风险模型中对 scikit-learn Ledoit–Wolf 常方差收缩的调用和有效前沿的最大夏普实现。沿用使用公开统计估计器并按交易日年化的思路。该库通过变量变换求最大夏普权重，本实现直接调用 scikit-learn，使用 SciPy 在原始权重空间求解，以便保留对源权重的惩罚。 [GitHub](https://github.com/PyPortfolio/PyPortfolioOpt) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [风险模型](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [有效前沿](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py)
- Kali-Uga 的 ETF 滚动优化笔记本（MIT）。参考其滚动训练、定期再平衡和按成交金额扣费的实验结构。该笔记本用上一收盘价建立新仓位，再用当日收盘计价。本实现统一在后续真实日线开盘报价上定量和模拟成交，按自然月调仓，使用同一目标池的等权对照及迁移惩罚。两项参考均仅采用方法思路，代码独立编写。 [GitHub](https://github.com/Kali-Uga/etf-portfolio-optimization) · [笔记本](https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb)

## 数据与回测口径

| 项目 | 设置 |
| --- | --- |
| 数据 | Yahoo Finance 免费公开日线，经 `yfinance` 读取美元计价价格与分配。原始下载表以首次获取的 UTC 时间为首行保存在 `data_cache/`。 |
| 源域与目标域 | 科技 XLK → IXN，金融 XLF → IXG，能源 XLE → IXC，医疗 XLV → IXJ，可选消费 XLY → RXI，工业 XLI → EXI。仅目标域参与组合模拟。 |
| 样本 | 自 2010 年起为估计预热。回测为 2014-01-02 至 2025-12-31。IS 截止于 2019-12-31，OOS 为 2020-01-02 至 2025-12-31。组合状态在 IS 和 OOS 之间连续。 |
| 信号和成交 | 用上月末交易日收盘后的数据计算信号。默认下一交易日开盘调仓，按当时的开盘价和可用资金计算数量。 |
| 成本与滑点 | 买入或卖出均按开盘成交金额计费用 5 bps、滑点 5 bps。目标金额同时预留两者所需资金。多头、无杠杆，允许碎股，现金不计息。 |
| 价格调整 | Yahoo 的拆股调整 Open 和 Close，关闭 `auto_adjust` 及 `repair`。信号和 BIL 的日收益以当日收盘价加当日每份分配再除以上一收盘价来计算。模拟中，除息日前已有的份额赚取分配，于除息日收盘记入现金。 |
| 对照与指标 | 目标域 ETF 每月等权，用同一成交与费用口径。超额夏普使用扣除 BIL 日收益后的均值与波动率。日尺度指标按 252 个交易日年化。换手为每年买卖成交金额之和相对开盘组合价值的比例，交易笔数按发生实际调仓的单个 ETF 方向计。 |

从本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。输出包含抓取时间、价格口径、IS 稳健性结果、策略与基准的 IS、OOS、全样本指标，以及最后一行的 `RESULTS_JSON`。

## 参数试验与前视自查

- `PARAM_COMBOS_TRIED: 5`。主规格固定采用 0.20；仅在 IS 内测试 0.10、0.30、0.00 三个替代系数，以及主规格下费用和滑点各翻倍。0.00 是同一目标池的无迁移对照。四组结果均只在终端的 `ROBUSTNESS` 输出中展示，主规格始终固定。
- **信号滞后。** 每个窗口结束于信号收盘。程序检查配置的信号至成交交易日间隔。成交日收盘仅用于盘后估值。开盘确定数量前，除息分配尚未记入可用现金。
- **可用时间。** 信号仅依赖已结束交易日的 ETF 价格及生效分配。BIL 只用于盘后绩效比较。模型无财报、宏观数据及其发布日期依赖。
- **拆股与分配。** 使用 Yahoo 同一拆股调整口径下的日线开盘、收盘及每份分配。组合仅使用价值和相对收益，后续拆股导致的整段单位比例换算相互抵消。分配在历史生效日纳入收益。
- **IS/OOS 隔离。** 稳健性拟合和模拟截断于 IS 末日。OOS 逐月使用当时已知的历史窗口重新估计模型，并沿用固定设置。等权对照使用相同的 OOS 日期和成交规则。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 名单是回顾性固定的存续样本，未模拟清盘基金和历史可选名单。全球 ETF 通常包含美国股票，与源域重叠会降低测得的分布差异。样本带有美元汇率、行业和基金选择暴露。
- IS/OOS 划分是历史回顾，2020 年附近的制度变化和疫情冲击可能影响结果。OOS 是滚动历史模拟。
- Yahoo 历史行情、拆股和分配存在回补或修订可能，缓存记录抓取时间，缺乏逐日原始发布快照。个别行情或分配错误可能传入拟合；源域和目标域均按美国上市 ETF 的交易时钟观察，其海外成分有不同的休市日和报价时间。
- 模拟按开盘报价一次性成交，使用固定比例滑点，忽略买卖价差变化、容量、税务、整数交易、流动性冲击及结算约束。除息日收盘将分配加入现金，简化了实际派息日期与应收分配处理。
- 论文还包含个股随机抽样、跨国家、跨行业及分钟级跨频率实验。本实现采用固定日线行业配对，追加了滚动估计、收缩协方差、迁移强度折减与执行规则，无法直接对比原论文实验。数值求解为多起点局部优化，缺少对全局最优的保证。 [原论文](https://arxiv.org/abs/2307.13546)
- 高斯 Wasserstein 距离只使用均值与协方差，难以描述尾部联动和状态切换。源夏普和目标均值均有估计误差，最大夏普目标可能导致权重集中。仅在 IS 做少量敏感性检查，基准为固定目标行业池等权，对照范围有限。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
