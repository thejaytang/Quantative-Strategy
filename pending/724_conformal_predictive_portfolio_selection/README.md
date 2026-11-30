# 724 Conformal Predictive Portfolio Selection

研究用途 · 已回测 · 待 Gatekeeper 复核

## 论文与策略

**Conformal Predictive Portfolio Selection**，Masahiro Kato，2024。[arXiv:2410.16333](https://arxiv.org/abs/2410.16333)

2024 年初稿用 2008–2019 年的月度股价收益，分别研究美国的 Apple、Microsoft、Amazon 和日本的 Toyota Motor、SoftBank Group、Keyence。2008–2010 年用于初始估计，2011–2019 年逐期更新估计并评估，论文假定调仓无交易成本。论文对每个候选组合的收益序列构造区间，先按下界取前 `m` 名，再从中选上界最高者。下界排序采用论文正文第 3.1 节及步骤 4 的定义。[2024 年初稿全文](https://arxiv.org/html/2410.16333v1)

本实现保留组合级区间和上述两阶段选择。用 9 只美国行业 ETF 枚举以 25% 为步长、单只目标权重至多 50% 的多头全投资组合，并加入全行业等权组合。每个组合用最近 3 个已知的月末收盘到收盘收益作滞后特征，直接预测对应的调仓开盘到下一次调仓开盘收益。按时间先用 36 条已实现标签拟合带截距的线性回归，再用随后 30 条的绝对预测误差校准对称区间。区间半径取从小到大第 `ceil((n+1)×(1−α))` 个误差，默认 `α=0.20`。按下界取前 10%（向上取整），然后选上界最高者。排序平局优先按下界，再按候选顺序处理。

ETF 池、权重网格、时间切分校准和显式开盘执行是本研究设定。采用时间切分校准简化论文逐个假设收益做循环块置换、重新拟合和检验反演的做法。组合筛选沿用论文的相对下界排序，即使所有区间下界为负也会选出一个全投资组合。原论文的结果基于少数事后选定的代表股票、单段历史和较简单的对照方法。

## 开源同类实现

- MAPIE（BSD-3-Clause）。阅读了 `SplitConformalRegressor` 的拟合与校准流程，以及 `TimeSeriesRegressor` 教程中等新标签观测后再更新残差的循环。这里沿用分开训练与校准标签、按时间检验标签可用性的思路，以 NumPy 独立实现逐组合分割校准。MAPIE 的时间序列教程使用 EnbPI 和 ACI，未实现论文的组合区间排序。[GitHub](https://github.com/scikit-learn-contrib/MAPIE) · [分割校准说明](https://github.com/scikit-learn-contrib/MAPIE/blob/master/doc/content/conformal-prediction/split-cross-conformal.md) · [时间序列教程](https://mapie.readthedocs.io/en/stable/generated/regression/1-quickstart/plot_ts-tutorial/) · [PyPI](https://pypi.org/project/MAPIE/)
- `036-conformal-prediction-trading`（MIT）。阅读了 README 中以校准绝对误差和区间端点生成信号的 Python 示例。该示例讲解单序列区间信号与 Kelly 仓位，配套 Rust 示例面向加密市场。这里采用多 ETF 候选组合、按时间切分及有资金约束的开盘成交。该项目仅作方法参考，回测未使用其数据、代码或仓位方案。[GitHub](https://github.com/suenot/036-conformal-prediction-trading)
- 查阅了作者论文页、arXiv 的代码索引和 QuantConnect 的条件组合优化示例。QuantConnect 示例用预测模型配置 ETF，但依赖另一个预测服务且没有共形校准。未找到原论文的官方代码或独立的完整复现包。检索词包括 `"Conformal Predictive Portfolio Selection" "Masahiro Kato" replication code GitHub`、`"2410.16333" GitHub`、`conformal prediction portfolio optimization ETF QuantConnect Quantopian notebook` 和 `MAPIE split conformal time series PyPI`。[作者页](https://masakat0.github.io/papers/conformal-predictive-portfolio-selection.html) · [arXiv](https://arxiv.org/abs/2410.16333) · [QuantConnect 示例](https://github.com/QuantConnect/HandsOnAITradingBook/blob/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py)

## 数据、执行与前视自检

- **数据和区间**　用 yfinance 下载公开的美国行业 ETF 日度开盘、收盘与分配事件。2008-01-01 至 2014-12-31 为预热期，样本内为 2015-01-01 至 2019-12-31，样本外为 2020-01-01 至 2025-12-31。首尾以实际交易日为准。SPY 在首个评估日开盘建仓并持续持有。超额夏普使用 BIL 的同期总回报。
- **信号滞后**　目标权重只用上一月最后一个交易日收盘时可知的信息。默认下一交易日开盘成交，按当日开盘价和开盘时可用资金确定数量，按当日收盘价计算成交后的日收益。每笔买卖按成交名义金额收取 5 bps 成本及 5 bps 滑点。模型允许分数份额。卖出所得扣除成本后可用于买入，现金余额始终非负。
- **数据可用时间**　只使用价格和除息日分配事件，无财报、宏观发布或数据修订输入。某次开盘至下次开盘的标签只有在终点开盘已经发生后才可训练或校准，恰好在即将成交的开盘才结束的标签须等到后续信号。
- **拆股与分配**　统一采用 yfinance 的拆股调整开盘和收盘价。将现金分配按除息日开盘再投资的总回报惯例向前链接，开盘估值仅依赖该日开盘和当时已生效的分配，无需当日收盘。该口径是总回报近似，分配的实际到账日可能晚于除息日。用收益比率和同一口径的分数份额消除未来拆股对历史价格单位的共同缩放。
- **样本隔离**　参数在运行前固定。敏感性只读到样本内末日。主路径在样本外继续用当时已经实现的标签滚动估计，参数和候选池固定，持仓跨样本边界延续。
- **幸存者偏差**　固定采用至今仍存在的九只早期行业 ETF，未模拟历史基金消失、入池或行业分类变化。ETF 历史市场价格反映基金当时持有的成分股及交易溢折价，固定 ETF 池仍有事后筛选风险。

自检逐笔核对开盘成交的资金约束，并用单独拟合复算首个信号的期限与样本切分。改变成交日收盘价后，当日成交数量一致。改变样本外价格后，样本内信号和日收益与只运行样本内的结果一致。模拟未来拆股缩放和未来分配后，两者生效前的总回报价保持一致。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 5`。含一组正式参数、两次仅变更误覆盖率至 0.15 或 0.25 的样本内检查、一次样本内训练窗延长至 48 条标签的检查，以及一次样本内成本与滑点均翻倍的检查。权重网格是每次信号内部的候选集，敏感性结果不参与正式配置选择。

月度标签有限，序列相关、波动聚集和结构变化会令经验覆盖率偏离名义水平。对多个候选组合排序后，被选组合的区间覆盖也可能下降。全投资的行业配置承担美国股市系统性风险，实际权重会在月内漂移。模拟用固定基点近似成交摩擦，开盘成交偏差和市场冲击可随流动性变化。

在本目录运行 `../.venv/bin/python strategy.py`。数据快照和原始抓取时间保存在 `./data_cache/`。脚本打印样本内、样本外、全期及对照指标，末行输出 `RESULTS_JSON`。换手率为年化的双边成交总额除以成交前组合价值，成交次数按成交标的计数。夏普以 252 个交易日年化，最大回撤从各评估区间起始价值计算。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
